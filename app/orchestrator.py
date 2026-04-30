\
from __future__ import annotations

import json
import uuid
from typing import Any, Dict, List, Optional, Type

from app.agents.activity_ops import ActivityOpsAgent
from app.agents.base import AgentContext, BaseAgent
from app.agents.content_ops import ContentOpsAgent
from app.agents.customer_service import CustomerServiceAgent
from app.agents.data_analyst import DataAnalystAgent
from app.agents.risk_control import RiskControlAgent
from app.agents.sales_ops import SalesOpsAgent
from app.agents.supervisor import SupervisorAgent
from app.agents.user_ops import UserOpsAgent
from app.db import db_session, utc_now
from app.llm import get_llm_client
from app.services.audit import add_audit_log


AGENT_CLASSES: List[Type[BaseAgent]] = [
    SupervisorAgent,
    DataAnalystAgent,
    UserOpsAgent,
    ActivityOpsAgent,
    ContentOpsAgent,
    CustomerServiceAgent,
    SalesOpsAgent,
    RiskControlAgent,
]


class Orchestrator:
    def __init__(self) -> None:
        llm = get_llm_client()
        self.agents: Dict[str, BaseAgent] = {cls.name: cls(llm) for cls in AGENT_CLASSES}

    def list_agents(self) -> List[Dict[str, Any]]:
        return [agent.info() for agent in self.agents.values()]

    async def create_and_run_task(self, tenant_id: str, channel: str, objective: str) -> Dict[str, Any]:
        task_id = str(uuid.uuid4())
        now = utc_now()

        with db_session() as conn:
            conn.execute(
                """
                INSERT INTO tasks(id, tenant_id, channel, objective, status, risk_level, result_json, error, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (task_id, tenant_id, channel, objective, "running", "unknown", None, None, now, now),
            )

        add_audit_log(
            actor="system",
            action="task_created",
            task_id=task_id,
            payload={"tenant_id": tenant_id, "channel": channel, "objective": objective},
        )

        try:
            result = await self.run_task(task_id=task_id, tenant_id=tenant_id, objective=objective)
            risk_level = result.get("risk_control", {}).get("risk_level", "unknown")
            status = "completed_waiting_approval" if risk_level in {"medium", "high"} else "completed"

            with db_session() as conn:
                conn.execute(
                    """
                    UPDATE tasks
                    SET status = ?, risk_level = ?, result_json = ?, updated_at = ?
                    WHERE id = ?
                    """,
                    (status, risk_level, json.dumps(result, ensure_ascii=False), utc_now(), task_id),
                )

            add_audit_log(
                actor="system",
                action="task_completed",
                task_id=task_id,
                payload={"status": status, "risk_level": risk_level},
            )
        except Exception as exc:
            with db_session() as conn:
                conn.execute(
                    """
                    UPDATE tasks
                    SET status = ?, error = ?, updated_at = ?
                    WHERE id = ?
                    """,
                    ("failed", str(exc), utc_now(), task_id),
                )
            add_audit_log(
                actor="system",
                action="task_failed",
                task_id=task_id,
                payload={"error": str(exc)},
            )
            raise

        return self.get_task(task_id)

    async def run_task(self, task_id: str, tenant_id: str, objective: str) -> Dict[str, Any]:
        memory: Dict[str, Any] = {}
        context = AgentContext(task_id=task_id, tenant_id=tenant_id, objective=objective, memory=memory)

        supervisor_output = await self._run_agent("supervisor", context, {"objective": objective})
        memory["supervisor"] = supervisor_output

        # 简单意图路由：客服/销售类任务额外执行对应 Agent。
        route_agents = ["data_analyst", "user_ops", "activity_ops", "content_ops"]
        if any(k in objective for k in ["客服", "FAQ", "问题", "投诉", "工单"]):
            route_agents.append("customer_service")
        if any(k in objective for k in ["销售", "线索", "商机", "成交", "客户跟进"]):
            route_agents.append("sales_ops")

        # 按依赖顺序执行。生产环境可替换为 DAG/工作流引擎。
        for agent_name in route_agents:
            if agent_name in self.agents:
                memory[agent_name] = await self._run_agent(
                    agent_name,
                    context,
                    {"supervisor": supervisor_output, "previous_outputs": memory},
                )

        memory["risk_control"] = await self._run_agent(
            "risk_control",
            context,
            {"all_outputs": memory},
        )

        final = self._compose_final_result(objective, memory)
        return final

    async def _run_agent(
        self,
        agent_name: str,
        context: AgentContext,
        input_data: Dict[str, Any],
    ) -> Dict[str, Any]:
        if agent_name not in self.agents:
            raise ValueError(f"Unknown agent: {agent_name}")

        run_id = str(uuid.uuid4())
        started = utc_now()

        with db_session() as conn:
            conn.execute(
                """
                INSERT INTO agent_runs(id, task_id, agent_name, status, input_json, output_json, error, started_at, ended_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    run_id,
                    context.task_id,
                    agent_name,
                    "running",
                    json.dumps(input_data, ensure_ascii=False),
                    None,
                    None,
                    started,
                    None,
                ),
            )

        try:
            output = await self.agents[agent_name].run(context, input_data)
            with db_session() as conn:
                conn.execute(
                    """
                    UPDATE agent_runs
                    SET status = ?, output_json = ?, ended_at = ?
                    WHERE id = ?
                    """,
                    ("completed", json.dumps(output, ensure_ascii=False), utc_now(), run_id),
                )
            return output
        except Exception as exc:
            with db_session() as conn:
                conn.execute(
                    """
                    UPDATE agent_runs
                    SET status = ?, error = ?, ended_at = ?
                    WHERE id = ?
                    """,
                    ("failed", str(exc), utc_now(), run_id),
                )
            raise

    def _compose_final_result(self, objective: str, memory: Dict[str, Any]) -> Dict[str, Any]:
        risk = memory.get("risk_control", {})
        return {
            "objective": objective,
            "executive_summary": {
                "task_type": memory.get("supervisor", {}).get("task_type", "运营自动化"),
                "risk_level": risk.get("risk_level", "unknown"),
                "auto_execute_allowed": bool(risk.get("approved", False)),
                "human_approval_required": bool(risk.get("required_human_approval", False)),
            },
            "supervisor": memory.get("supervisor"),
            "data_analyst": memory.get("data_analyst"),
            "user_ops": memory.get("user_ops"),
            "activity_ops": memory.get("activity_ops"),
            "content_ops": memory.get("content_ops"),
            "customer_service": memory.get("customer_service"),
            "sales_ops": memory.get("sales_ops"),
            "risk_control": risk,
            "next_steps": self._next_steps(risk),
        }

    def _next_steps(self, risk: Dict[str, Any]) -> List[str]:
        level = risk.get("risk_level", "unknown")
        if level == "low":
            return [
                "可进入自动执行或定时执行流程。",
                "建议持续监控关键指标并生成复盘报告。",
            ]
        if level == "medium":
            return [
                "需要运营负责人确认活动规则、触达对象和内容。",
                "审批通过后再接入短信、邮件、企微等执行渠道。",
            ]
        if level == "high":
            return [
                "不建议自动执行。",
                "请提交法务、财务或业务负责人审批。",
                "仅允许输出建议，不允许直接执行资金、合同、退款、价格等操作。",
            ]
        return ["风险等级未知，请人工复核。"]

    def get_task(self, task_id: str) -> Dict[str, Any]:
        with db_session() as conn:
            task = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
            if not task:
                raise KeyError(f"Task not found: {task_id}")
            runs = conn.execute(
                "SELECT * FROM agent_runs WHERE task_id = ? ORDER BY started_at ASC",
                (task_id,),
            ).fetchall()

        def loads(x: Optional[str]) -> Optional[Dict[str, Any]]:
            if not x:
                return None
            return json.loads(x)

        return {
            "id": task["id"],
            "tenant_id": task["tenant_id"],
            "channel": task["channel"],
            "objective": task["objective"],
            "status": task["status"],
            "risk_level": task["risk_level"],
            "result": loads(task["result_json"]),
            "error": task["error"],
            "created_at": task["created_at"],
            "updated_at": task["updated_at"],
            "agent_runs": [
                {
                    "id": r["id"],
                    "task_id": r["task_id"],
                    "agent_name": r["agent_name"],
                    "status": r["status"],
                    "input": loads(r["input_json"]),
                    "output": loads(r["output_json"]),
                    "error": r["error"],
                    "started_at": r["started_at"],
                    "ended_at": r["ended_at"],
                }
                for r in runs
            ],
        }


orchestrator = Orchestrator()

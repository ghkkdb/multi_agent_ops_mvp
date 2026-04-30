\
from __future__ import annotations

import json
from typing import Any, Dict

from app.agents.base import AgentContext, BaseAgent
from app.services.knowledge_base import search_documents


class SupervisorAgent(BaseAgent):
    name = "supervisor"
    role = "运营主管 Agent"
    capabilities = ["任务理解", "任务拆解", "Agent 编排", "结果汇总", "审批判断"]

    async def run(self, context: AgentContext, input_data: Dict[str, Any]) -> Dict[str, Any]:
        kb = search_documents(context.tenant_id, context.objective, limit=3)

        schema_hint = {
            "task_type": "string",
            "goal": "string",
            "subtasks": [{"agent": "string", "task": "string"}],
            "requires_human_approval": "boolean",
        }

        prompt = f"""
请作为运营主管 Agent，对运营任务进行理解和拆解。

任务目标：
{context.objective}

可参考知识：
{json.dumps(kb, ensure_ascii=False)}

请输出 JSON：
- task_type
- goal
- subtasks: 每项包含 agent 和 task
- requires_human_approval
"""
        result = await self.llm.generate_json(
            system="你是企业运营自动化系统中的运营主管 Agent，擅长把复杂运营目标拆解为可执行任务。",
            user=prompt,
            schema_hint=schema_hint,
        )

        # MVP 固定补齐推荐链路，避免真实 LLM 少分配关键 Agent。
        required_agents = ["data_analyst", "user_ops", "activity_ops", "content_ops", "risk_control"]
        existing = {x.get("agent") for x in result.get("subtasks", []) if isinstance(x, dict)}
        for agent in required_agents:
            if agent not in existing:
                result.setdefault("subtasks", []).append({"agent": agent, "task": f"执行 {agent} 专项分析"})

        result["knowledge_refs"] = kb
        return result

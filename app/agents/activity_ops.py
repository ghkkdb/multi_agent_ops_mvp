\
from __future__ import annotations

import json
from typing import Any, Dict

from app.agents.base import AgentContext, BaseAgent


class ActivityOpsAgent(BaseAgent):
    name = "activity_ops"
    role = "活动运营 Agent"
    capabilities = ["活动策划", "活动机制", "节奏规划", "ROI 预估", "复盘指标"]

    async def run(self, context: AgentContext, input_data: Dict[str, Any]) -> Dict[str, Any]:
        data_result = context.memory.get("data_analyst", {})
        user_result = context.memory.get("user_ops", {})

        schema_hint = {
            "activity_name": "string",
            "target": "string",
            "mechanism": "string",
            "timeline": [{"day": "string", "action": "string"}],
            "budget_estimate": "object",
            "kpis": ["string"],
            "risks": ["string"],
            "expected_roi": "string",
        }

        prompt = f"""
请作为活动运营 Agent，设计一个可执行的运营活动方案。

任务目标：
{context.objective}

数据分析：
{json.dumps(data_result, ensure_ascii=False)}

用户运营策略：
{json.dumps(user_result, ensure_ascii=False)}

输出 JSON。
"""
        return await self.llm.generate_json(
            system="你是活动运营 Agent，擅长制定活动目标、机制、预算、节奏和复盘指标。",
            user=prompt,
            schema_hint=schema_hint,
        )

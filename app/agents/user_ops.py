\
from __future__ import annotations

import json
from typing import Any, Dict

from app.agents.base import AgentContext, BaseAgent
from app.services.tools import tool_registry


class UserOpsAgent(BaseAgent):
    name = "user_ops"
    role = "用户运营 Agent"
    capabilities = ["用户分层", "生命周期运营", "流失预警", "促活策略"]

    async def run(self, context: AgentContext, input_data: Dict[str, Any]) -> Dict[str, Any]:
        segments = tool_registry.query_user_segments(context.tenant_id)
        data_result = context.memory.get("data_analyst", {})

        schema_hint = {
            "segments": [{"segment": "string", "strategy": "string", "priority": "string"}],
            "target_segments": ["string"],
            "lifecycle_strategy": "object",
            "recommendations": ["string"],
            "confidence": "number",
        }

        prompt = f"""
请作为用户运营 Agent，根据任务目标、数据分析结果和用户分层，制定生命周期运营策略。

任务目标：
{context.objective}

数据分析结果：
{json.dumps(data_result, ensure_ascii=False)}

用户分层：
{json.dumps(segments, ensure_ascii=False)}

输出 JSON。
"""
        result = await self.llm.generate_json(
            system="你是用户运营 Agent，擅长用户分群、留存、促活、召回和会员运营。",
            user=prompt,
            schema_hint=schema_hint,
        )
        result["raw_segments"] = segments
        return result

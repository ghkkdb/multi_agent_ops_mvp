\
from __future__ import annotations

import json
from typing import Any, Dict

from app.agents.base import AgentContext, BaseAgent


class SalesOpsAgent(BaseAgent):
    name = "sales_ops"
    role = "销售运营 Agent"
    capabilities = ["线索评分", "销售话术", "商机判断", "跟进建议", "销售日报"]

    async def run(self, context: AgentContext, input_data: Dict[str, Any]) -> Dict[str, Any]:
        schema_hint = {
            "lead_score_rules": ["string"],
            "followup_script": ["string"],
            "deal_probability_factors": ["string"],
            "recommendations": ["string"],
        }

        prompt = f"""
请作为销售运营 Agent，围绕以下目标生成销售运营建议。

任务目标：
{context.objective}

上下文：
{json.dumps(context.memory, ensure_ascii=False)}

输出 JSON。
"""
        return await self.llm.generate_json(
            system="你是销售运营 Agent，擅长线索评分、商机分析和销售跟进策略。",
            user=prompt,
            schema_hint=schema_hint,
        )

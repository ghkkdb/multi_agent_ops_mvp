\
from __future__ import annotations

import json
from typing import Any, Dict

from app.agents.base import AgentContext, BaseAgent


class ContentOpsAgent(BaseAgent):
    name = "content_ops"
    role = "内容运营 Agent"
    capabilities = ["营销文案", "A/B 测试", "品牌语气", "CTA 优化", "多渠道内容"]

    async def run(self, context: AgentContext, input_data: Dict[str, Any]) -> Dict[str, Any]:
        activity = context.memory.get("activity_ops", {})
        user_ops = context.memory.get("user_ops", {})

        schema_hint = {
            "channel_contents": {
                "sms": ["string"],
                "email": [{"subject": "string", "body": "string"}],
                "wechat": ["string"],
                "push": ["string"],
            },
            "ab_test": [{"version": "string", "hypothesis": "string", "content": "string"}],
            "brand_tone_check": "string",
            "cta": ["string"],
        }

        prompt = f"""
请作为内容运营 Agent，根据运营活动和用户策略生成多渠道触达内容。

任务目标：
{context.objective}

活动方案：
{json.dumps(activity, ensure_ascii=False)}

用户策略：
{json.dumps(user_ops, ensure_ascii=False)}

输出 JSON。
"""
        return await self.llm.generate_json(
            system="你是内容运营 Agent，擅长生成可转化、可 A/B 测试、符合品牌语气的内容。",
            user=prompt,
            schema_hint=schema_hint,
        )

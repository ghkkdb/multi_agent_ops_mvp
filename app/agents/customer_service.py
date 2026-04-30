\
from __future__ import annotations

import json
from typing import Any, Dict

from app.agents.base import AgentContext, BaseAgent
from app.services.knowledge_base import search_documents


class CustomerServiceAgent(BaseAgent):
    name = "customer_service"
    role = "客服 Agent"
    capabilities = ["FAQ 回复", "意图识别", "情绪识别", "工单分类", "转人工判断"]

    async def run(self, context: AgentContext, input_data: Dict[str, Any]) -> Dict[str, Any]:
        refs = search_documents(context.tenant_id, context.objective, limit=5)

        schema_hint = {
            "intent": "string",
            "answer": "string",
            "need_human": "boolean",
            "emotion": "string",
            "ticket_category": "string",
            "knowledge_refs": ["string"],
        }

        prompt = f"""
请作为客服 Agent，根据知识库回答或分类以下问题。

用户问题/任务：
{context.objective}

知识库：
{json.dumps(refs, ensure_ascii=False)}

输出 JSON。
"""
        result = await self.llm.generate_json(
            system="你是客服 Agent，擅长基于知识库回答问题、分类工单、识别情绪和判断是否转人工。",
            user=prompt,
            schema_hint=schema_hint,
        )
        result["knowledge_refs"] = refs
        return result

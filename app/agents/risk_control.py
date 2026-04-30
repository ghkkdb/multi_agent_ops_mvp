\
from __future__ import annotations

import json
from typing import Any, Dict, List

from app.agents.base import AgentContext, BaseAgent


HIGH_RISK_KEYWORDS = ["退款", "合同", "财务", "价格调整", "删除数据", "赔偿", "发票", "法务"]
MEDIUM_RISK_KEYWORDS = ["短信", "邮件", "推送", "优惠", "折扣", "活动", "触达", "群发", "用户数据"]


class RiskControlAgent(BaseAgent):
    name = "risk_control"
    role = "审核与风控 Agent"
    capabilities = ["内容合规", "敏感词检测", "权限校验", "风险分级", "审批判断"]

    def _keyword_risk(self, text: str) -> Dict[str, Any]:
        hits: List[str] = []
        for k in HIGH_RISK_KEYWORDS:
            if k in text:
                hits.append(k)
        if hits:
            return {"risk_level": "high", "hits": hits}

        for k in MEDIUM_RISK_KEYWORDS:
            if k in text:
                hits.append(k)
        if hits:
            return {"risk_level": "medium", "hits": hits}

        return {"risk_level": "low", "hits": []}

    async def run(self, context: AgentContext, input_data: Dict[str, Any]) -> Dict[str, Any]:
        payload = {
            "objective": context.objective,
            "agent_outputs": context.memory,
        }
        text = json.dumps(payload, ensure_ascii=False)
        keyword_risk = self._keyword_risk(text)

        schema_hint = {
            "risk_level": "low|medium|high",
            "approved": "boolean",
            "reason": "string",
            "blocked_items": ["string"],
            "required_human_approval": "boolean",
        }

        prompt = f"""
请作为风控审核 Agent，审核以下运营自动化方案。

任务和各 Agent 输出：
{text}

关键词初步风险识别：
{json.dumps(keyword_risk, ensure_ascii=False)}

请输出 JSON：
- risk_level: low / medium / high
- approved: 是否允许自动执行
- reason
- blocked_items
- required_human_approval
"""
        result = await self.llm.generate_json(
            system="你是企业运营自动化系统中的风控审核 Agent，必须保守、可审计、以降低业务风险为第一优先级。",
            user=prompt,
            schema_hint=schema_hint,
        )

        # 规则优先于模型，防止模型误放行。
        model_level = str(result.get("risk_level", "low")).lower()
        level_order = {"low": 1, "medium": 2, "high": 3}
        final_level = keyword_risk["risk_level"]
        if level_order.get(model_level, 1) > level_order.get(final_level, 1):
            final_level = model_level

        result["risk_level"] = final_level
        result["keyword_hits"] = keyword_risk["hits"]
        result["required_human_approval"] = final_level in {"medium", "high"}
        result["approved"] = final_level == "low"
        if final_level != "low" and not result.get("blocked_items"):
            result["blocked_items"] = ["当前任务存在中高风险动作，需要人工审批后执行。"]

        return result

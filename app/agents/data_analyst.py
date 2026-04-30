\
from __future__ import annotations

import json
from typing import Any, Dict

from app.agents.base import AgentContext, BaseAgent
from app.services.tools import tool_registry


class DataAnalystAgent(BaseAgent):
    name = "data_analyst"
    role = "数据分析 Agent"
    capabilities = ["指标查询", "异常识别", "趋势判断", "运营洞察"]

    async def run(self, context: AgentContext, input_data: Dict[str, Any]) -> Dict[str, Any]:
        metrics = tool_registry.query_operational_metrics(context.tenant_id, period_days=30)

        schema_hint = {
            "summary": "string",
            "key_metrics": "object",
            "insights": ["string"],
            "risks": ["string"],
            "recommendations": ["string"],
            "confidence": "number",
        }

        prompt = f"""
请基于以下运营指标完成分析。

任务目标：
{context.objective}

指标数据：
{json.dumps(metrics, ensure_ascii=False)}

输出 JSON，必须包含 summary、key_metrics、insights、risks、recommendations、confidence。
"""
        result = await self.llm.generate_json(
            system="你是数据分析 Agent，擅长从运营数据中发现问题、解释原因并给出建议。",
            user=prompt,
            schema_hint=schema_hint,
        )
        result["raw_metrics"] = metrics
        return result

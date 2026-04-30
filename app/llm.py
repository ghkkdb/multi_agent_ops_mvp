\
from __future__ import annotations

import json
from typing import Any, Dict, List, Optional
import httpx

from app.config import get_settings


class LLMClient:
    async def generate_json(
        self,
        system: str,
        user: str,
        schema_hint: Optional[Dict[str, Any]] = None,
        temperature: float = 0.2,
    ) -> Dict[str, Any]:
        raise NotImplementedError


class MockLLMClient(LLMClient):
    """本地开发默认 LLM。它不追求智能，只保证流程可跑通。"""

    async def generate_json(
        self,
        system: str,
        user: str,
        schema_hint: Optional[Dict[str, Any]] = None,
        temperature: float = 0.2,
    ) -> Dict[str, Any]:
        lower = user.lower()

        if "risk" in lower or "风控" in user or "审核" in user:
            risk = "medium" if any(k in user for k in ["短信", "邮件", "价格", "优惠", "退款", "合同", "触达"]) else "low"
            return {
                "risk_level": risk,
                "approved": risk == "low",
                "reason": "Mock 审核：低风险可自动执行，中高风险建议人工确认。",
                "blocked_items": [] if risk == "low" else ["涉及用户触达或营销规则，建议人工审批"],
            }

        if "plan" in lower or "拆解" in user or "任务" in user:
            return {
                "task_type": "运营自动化",
                "goal": user[:120],
                "subtasks": [
                    {"agent": "data_analyst", "task": "查询并分析关键运营指标"},
                    {"agent": "user_ops", "task": "完成用户分层和生命周期判断"},
                    {"agent": "activity_ops", "task": "设计运营活动机制"},
                    {"agent": "content_ops", "task": "生成触达内容与 A/B 版本"},
                    {"agent": "risk_control", "task": "审核风险、权限和合规性"},
                ],
                "requires_human_approval": True,
            }

        return {
            "summary": f"Mock 输出：已处理任务：{user[:100]}",
            "insights": [
                "核心指标存在可优化空间",
                "建议优先从低风险、可追踪、可复盘的触达动作开始",
                "需要建立 A/B 测试与效果归因机制",
            ],
            "recommendations": [
                "先对用户进行分层",
                "针对沉默用户设计召回策略",
                "配置人工审批节点后再执行触达",
            ],
            "confidence": 0.72,
        }


class OpenAICompatibleLLMClient(LLMClient):
    """OpenAI-compatible Chat Completions 客户端。"""

    def __init__(self) -> None:
        self.settings = get_settings()

    async def generate_json(
        self,
        system: str,
        user: str,
        schema_hint: Optional[Dict[str, Any]] = None,
        temperature: float = 0.2,
    ) -> Dict[str, Any]:
        if not self.settings.openai_api_key:
            raise RuntimeError("OPENAI_API_KEY 未配置。请在 .env 中设置，或使用 LLM_PROVIDER=mock。")

        json_instruction = (
            "你必须只输出合法 JSON，不要输出 Markdown，不要输出解释文字。"
            "如果无法确定，请用 null 或空数组表达。"
        )
        if schema_hint:
            json_instruction += f"\nJSON 结构参考：{json.dumps(schema_hint, ensure_ascii=False)}"

        payload = {
            "model": self.settings.openai_model,
            "temperature": temperature,
            "messages": [
                {"role": "system", "content": system + "\n" + json_instruction},
                {"role": "user", "content": user},
            ],
        }

        headers = {
            "Authorization": f"Bearer {self.settings.openai_api_key}",
            "Content-Type": "application/json",
        }

        async with httpx.AsyncClient(timeout=60) as client:
            resp = await client.post(
                f"{self.settings.openai_base_url}/chat/completions",
                headers=headers,
                json=payload,
            )
            resp.raise_for_status()
            data = resp.json()

        content = data["choices"][0]["message"]["content"]
        try:
            return json.loads(content)
        except json.JSONDecodeError as exc:
            raise RuntimeError(f"模型没有返回合法 JSON：{content[:500]}") from exc


def get_llm_client() -> LLMClient:
    settings = get_settings()
    if settings.llm_provider == "openai":
        return OpenAICompatibleLLMClient()
    return MockLLMClient()

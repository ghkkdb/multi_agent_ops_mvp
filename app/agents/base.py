\
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List

from app.llm import LLMClient


@dataclass
class AgentContext:
    task_id: str
    tenant_id: str
    objective: str
    memory: Dict[str, Any]


class BaseAgent:
    name: str = "base"
    role: str = "基础 Agent"
    capabilities: List[str] = []

    def __init__(self, llm: LLMClient) -> None:
        self.llm = llm

    async def run(self, context: AgentContext, input_data: Dict[str, Any]) -> Dict[str, Any]:
        raise NotImplementedError

    def info(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "role": self.role,
            "capabilities": self.capabilities,
        }

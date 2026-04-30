\
from __future__ import annotations

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class TaskCreate(BaseModel):
    objective: str = Field(..., min_length=4, description="运营目标或任务描述")
    tenant_id: str = Field(default="demo", description="租户 ID")
    channel: str = Field(default="web", description="任务来源渠道")


class TaskResponse(BaseModel):
    id: str
    tenant_id: str
    channel: str
    objective: str
    status: str
    risk_level: str
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    created_at: str
    updated_at: str


class AgentRunResponse(BaseModel):
    id: str
    task_id: str
    agent_name: str
    status: str
    input: Optional[Dict[str, Any]] = None
    output: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    started_at: str
    ended_at: Optional[str] = None


class TaskDetailResponse(TaskResponse):
    agent_runs: List[AgentRunResponse] = []


class KnowledgeDocumentCreate(BaseModel):
    title: str = Field(..., min_length=1)
    content: str = Field(..., min_length=1)
    tags: List[str] = Field(default_factory=list)
    tenant_id: str = "demo"


class KnowledgeDocumentResponse(BaseModel):
    id: str
    tenant_id: str
    title: str
    content: str
    tags: List[str]
    created_at: str
    updated_at: str


class KnowledgeSearchResult(BaseModel):
    id: str
    title: str
    content: str
    tags: List[str]
    score: float


class AgentInfo(BaseModel):
    name: str
    role: str
    capabilities: List[str]

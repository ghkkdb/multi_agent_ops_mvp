\
from __future__ import annotations

from pathlib import Path
from typing import List

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from app.config import get_settings
from app.db import init_db
from app.orchestrator import orchestrator
from app.schemas import (
    AgentInfo,
    KnowledgeDocumentCreate,
    KnowledgeDocumentResponse,
    KnowledgeSearchResult,
    TaskCreate,
    TaskDetailResponse,
)
from app.services.knowledge_base import create_document, search_documents


settings = get_settings()
app = FastAPI(title=settings.app_name, version="0.1.0")

static_dir = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")


@app.on_event("startup")
async def startup_event() -> None:
    init_db()


@app.get("/", response_class=HTMLResponse)
async def index() -> str:
    html = static_dir / "index.html"
    return html.read_text(encoding="utf-8")


@app.get("/health")
async def health() -> dict:
    return {"status": "ok", "app": settings.app_name}


@app.get("/api/agents", response_model=List[AgentInfo])
async def list_agents() -> List[dict]:
    return orchestrator.list_agents()


@app.post("/api/tasks", response_model=TaskDetailResponse)
async def create_task(payload: TaskCreate) -> dict:
    try:
        return await orchestrator.create_and_run_task(
            tenant_id=payload.tenant_id,
            channel=payload.channel,
            objective=payload.objective,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.get("/api/tasks/{task_id}", response_model=TaskDetailResponse)
async def get_task(task_id: str) -> dict:
    try:
        return orchestrator.get_task(task_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/api/kb/documents", response_model=KnowledgeDocumentResponse)
async def add_kb_document(payload: KnowledgeDocumentCreate) -> dict:
    return create_document(
        tenant_id=payload.tenant_id,
        title=payload.title,
        content=payload.content,
        tags=payload.tags,
    )


@app.get("/api/kb/search", response_model=List[KnowledgeSearchResult])
async def search_kb(
    q: str = Query(..., min_length=1),
    tenant_id: str = "demo",
    limit: int = Query(5, ge=1, le=20),
) -> List[dict]:
    return search_documents(tenant_id=tenant_id, query=q, limit=limit)

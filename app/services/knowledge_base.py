\
from __future__ import annotations

import json
import re
import uuid
from collections import Counter
from typing import Dict, List

from app.db import db_session, utc_now


TOKEN_RE = re.compile(r"[\u4e00-\u9fff]|[a-zA-Z0-9_]+")


def tokenize(text: str) -> List[str]:
    return [x.lower() for x in TOKEN_RE.findall(text)]


def create_document(tenant_id: str, title: str, content: str, tags: List[str]) -> Dict:
    now = utc_now()
    doc_id = str(uuid.uuid4())
    with db_session() as conn:
        conn.execute(
            """
            INSERT INTO kb_documents(id, tenant_id, title, content, tags_json, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (doc_id, tenant_id, title, content, json.dumps(tags, ensure_ascii=False), now, now),
        )
    return {
        "id": doc_id,
        "tenant_id": tenant_id,
        "title": title,
        "content": content,
        "tags": tags,
        "created_at": now,
        "updated_at": now,
    }


def search_documents(tenant_id: str, query: str, limit: int = 5) -> List[Dict]:
    q_tokens = tokenize(query)
    if not q_tokens:
        return []

    q_counter = Counter(q_tokens)
    results = []

    with db_session() as conn:
        rows = conn.execute(
            """
            SELECT id, tenant_id, title, content, tags_json, created_at, updated_at
            FROM kb_documents
            WHERE tenant_id = ?
            """,
            (tenant_id,),
        ).fetchall()

    for row in rows:
        tags = json.loads(row["tags_json"] or "[]")
        text = f"{row['title']} {row['content']} {' '.join(tags)}"
        d_counter = Counter(tokenize(text))

        overlap = sum(min(q_counter[t], d_counter[t]) for t in q_counter)
        title_boost = 2.0 if any(t in tokenize(row["title"]) for t in q_counter) else 0.0
        tag_boost = 1.5 if any(t in tokenize(" ".join(tags)) for t in q_counter) else 0.0
        score = overlap + title_boost + tag_boost

        if score > 0:
            results.append(
                {
                    "id": row["id"],
                    "title": row["title"],
                    "content": row["content"][:1000],
                    "tags": tags,
                    "score": float(score),
                }
            )

    results.sort(key=lambda x: x["score"], reverse=True)
    return results[:limit]

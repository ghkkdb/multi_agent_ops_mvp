\
from __future__ import annotations

import json
import uuid
from typing import Any, Dict, Optional

from app.db import db_session, utc_now


def add_audit_log(
    *,
    actor: str,
    action: str,
    task_id: Optional[str] = None,
    payload: Optional[Dict[str, Any]] = None,
) -> None:
    with db_session() as conn:
        conn.execute(
            """
            INSERT INTO audit_logs(id, task_id, actor, action, payload_json, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                str(uuid.uuid4()),
                task_id,
                actor,
                action,
                json.dumps(payload or {}, ensure_ascii=False),
                utc_now(),
            ),
        )

import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional


DEFAULT_DB_PATH = Path(__file__).resolve().parents[2] / "data" / "clinical_consultations.db"
DB_PATH = Path(os.getenv("CLINICAL_DB_PATH", DEFAULT_DB_PATH))


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db() -> None:
    with _connect() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS consultations (
                thread_id TEXT PRIMARY KEY,
                patient_case TEXT NOT NULL DEFAULT '',
                status TEXT NOT NULL DEFAULT 'unknown',
                state_json TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )


def save_consultation(
    thread_id: str,
    state: Dict[str, Any],
    status: Optional[str] = None,
) -> Dict[str, Any]:
    init_db()

    stored_state = dict(state)
    stored_state["thread_id"] = thread_id

    resolved_status = status or stored_state.get("next") or stored_state.get("status") or "unknown"
    stored_state["status"] = resolved_status

    patient_case = str(stored_state.get("patient_case") or "")
    now = _utc_now()
    state_json = json.dumps(stored_state, ensure_ascii=False)

    with _connect() as connection:
        existing = connection.execute(
            "SELECT created_at FROM consultations WHERE thread_id = ?",
            (thread_id,),
        ).fetchone()
        created_at = existing["created_at"] if existing else now

        connection.execute(
            """
            INSERT INTO consultations (
                thread_id, patient_case, status, state_json, created_at, updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(thread_id) DO UPDATE SET
                patient_case = excluded.patient_case,
                status = excluded.status,
                state_json = excluded.state_json,
                updated_at = excluded.updated_at
            """,
            (thread_id, patient_case, resolved_status, state_json, created_at, now),
        )

    return stored_state


def get_consultation(thread_id: str) -> Optional[Dict[str, Any]]:
    init_db()

    with _connect() as connection:
        row = connection.execute(
            "SELECT state_json FROM consultations WHERE thread_id = ?",
            (thread_id,),
        ).fetchone()

    if row is None:
        return None

    state = json.loads(row["state_json"])
    state["thread_id"] = thread_id
    return state


def list_consultations() -> List[Dict[str, Any]]:
    init_db()

    with _connect() as connection:
        rows = connection.execute(
            """
            SELECT thread_id, patient_case, status, state_json, updated_at
            FROM consultations
            ORDER BY updated_at DESC
            """
        ).fetchall()

    consultations = []
    for row in rows:
        try:
            state = json.loads(row["state_json"])
        except json.JSONDecodeError:
            state = {}

        consultations.append(
            {
                "thread_id": row["thread_id"],
                "patient_case": row["patient_case"] or state.get("patient_case", "Non renseigné"),
                "status": row["status"] or state.get("next", state.get("status", "unknown")),
                "updated_at": row["updated_at"],
            }
        )

    return consultations


def delete_consultation(thread_id: str) -> bool:
    init_db()

    with _connect() as connection:
        cursor = connection.execute(
            "DELETE FROM consultations WHERE thread_id = ?",
            (thread_id,),
        )

    return cursor.rowcount > 0


def clear_consultations() -> None:
    init_db()

    with _connect() as connection:
        connection.execute("DELETE FROM consultations")

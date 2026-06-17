"""
Session History Manager
────────────────────────
Persists all research sessions to SQLite (free, local).
Enables the "past researches" UI panel.
"""
import sqlite3
import json
import os
from datetime import datetime
from typing import List, Dict, Any

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "sessions.db")


def _get_conn():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with _get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                id TEXT PRIMARY KEY,
                task TEXT NOT NULL,
                session_name TEXT,
                final_report TEXT,
                critic_score REAL,
                iterations INTEGER,
                fact_check_stats TEXT,
                followup_questions TEXT,
                status TEXT,
                created_at TEXT
            )
        """)
        conn.commit()


def save_session(state: dict):
    init_db()
    with _get_conn() as conn:
        conn.execute("""
            INSERT OR REPLACE INTO sessions VALUES (?,?,?,?,?,?,?,?,?,?)
        """, (
            state.get("session_id"),
            state.get("task", ""),
            state.get("session_name", state.get("task", "")[:50]),
            state.get("final_report", ""),
            state.get("critic_score", 0),
            state.get("iteration", 0),
            json.dumps(state.get("fact_check_stats", {})),
            json.dumps(state.get("followup_questions", [])),
            state.get("status", "complete"),
            datetime.now().isoformat(),
        ))
        conn.commit()


def list_sessions(limit: int = 20) -> List[Dict[str, Any]]:
    init_db()
    with _get_conn() as conn:
        rows = conn.execute(
            "SELECT id, task, session_name, critic_score, iterations, status, created_at "
            "FROM sessions ORDER BY created_at DESC LIMIT ?", (limit,)
        ).fetchall()
    return [dict(r) for r in rows]


def get_session(session_id: str) -> Dict[str, Any] | None:
    init_db()
    with _get_conn() as conn:
        row = conn.execute(
            "SELECT * FROM sessions WHERE id=?", (session_id,)
        ).fetchone()
    if not row:
        return None
    d = dict(row)
    d["fact_check_stats"] = json.loads(d.get("fact_check_stats") or "{}")
    d["followup_questions"] = json.loads(d.get("followup_questions") or "[]")
    return d


def delete_session(session_id: str):
    init_db()
    with _get_conn() as conn:
        conn.execute("DELETE FROM sessions WHERE id=?", (session_id,))
        conn.commit()

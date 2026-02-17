from __future__ import annotations

import sqlite3
from pathlib import Path

from app.config import settings


def _get_conn() -> sqlite3.Connection:
    Path(settings.db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(settings.db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with _get_conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS chat_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ts DATETIME DEFAULT CURRENT_TIMESTAMP,
                session_id TEXT NOT NULL,
                user_text TEXT NOT NULL,
                bot_text TEXT NOT NULL,
                emotion TEXT NOT NULL,
                intent TEXT NOT NULL,
                risk_level TEXT NOT NULL,
                latency_ms REAL NOT NULL
            )
            """
        )


def insert_log(
    session_id: str,
    user_text: str,
    bot_text: str,
    emotion: str,
    intent: str,
    risk_level: str,
    latency_ms: float,
) -> None:
    with _get_conn() as conn:
        conn.execute(
            """
            INSERT INTO chat_logs
            (session_id, user_text, bot_text, emotion, intent, risk_level, latency_ms)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (session_id, user_text, bot_text, emotion, intent, risk_level, latency_ms),
        )


def get_metrics() -> dict:
    with _get_conn() as conn:
        total = conn.execute("SELECT COUNT(*) AS count FROM chat_logs").fetchone()["count"]
        crisis = conn.execute(
            "SELECT COUNT(*) AS count FROM chat_logs WHERE risk_level = 'high'"
        ).fetchone()["count"]
        avg_latency = conn.execute(
            "SELECT COALESCE(AVG(latency_ms), 0) AS avg_latency FROM chat_logs"
        ).fetchone()["avg_latency"]

        rows = conn.execute(
            """
            SELECT emotion, COUNT(*) AS count
            FROM chat_logs
            GROUP BY emotion
            ORDER BY count DESC
            LIMIT 5
            """
        ).fetchall()

    return {
        "total_messages": int(total or 0),
        "crisis_count": int(crisis or 0),
        "avg_latency_ms": float(avg_latency or 0),
        "top_emotions": {row["emotion"]: int(row["count"]) for row in rows},
    }


def get_session_history(session_id: str, limit: int = 100) -> list[dict]:
    with _get_conn() as conn:
        rows = conn.execute(
            """
            SELECT ts, user_text, bot_text, emotion, intent, risk_level
            FROM chat_logs
            WHERE session_id = ?
            ORDER BY id ASC
            LIMIT ?
            """,
            (session_id, limit),
        ).fetchall()
    return [dict(row) for row in rows]


def get_recent_sessions(limit: int = 20) -> list[dict]:
    with _get_conn() as conn:
        rows = conn.execute(
            """
            SELECT
                s.session_id,
                SUBSTR(COALESCE(f.user_text, 'Untitled chat'), 1, 64) AS title,
                s.turns,
                s.last_ts
            FROM (
                SELECT session_id, COUNT(*) AS turns, MAX(ts) AS last_ts, MIN(id) AS first_id
                FROM chat_logs
                GROUP BY session_id
            ) s
            LEFT JOIN chat_logs f ON f.id = s.first_id
            ORDER BY s.last_ts DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return [dict(row) for row in rows]

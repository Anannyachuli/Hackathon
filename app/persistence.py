"""
Privacy-first event persistence. Stores only RiskEvent fields; never full message text.
"""
import sqlite3
import uuid
from pathlib import Path

from app.config import DATABASE_URL
from app.models import RiskEvent


def _get_sqlite_path() -> str:
    """Resolve SQLite path from DATABASE_URL (e.g. sqlite:///safety.db)."""
    if DATABASE_URL.startswith("sqlite:///"):
        path = DATABASE_URL.replace("sqlite:///", "", 1)
        if path == ":memory:":
            return ":memory:"
        # Relative path is relative to cwd; make absolute for consistency
        if not path.startswith("/"):
            return str(Path.cwd() / path)
        return path
    return ":memory:"


def _conn():
    path = _get_sqlite_path()
    return sqlite3.connect(path)


def init_db() -> None:
    """Create risk_events table if it does not exist."""
    sql = """
    CREATE TABLE IF NOT EXISTS risk_events (
        event_id TEXT PRIMARY KEY,
        child_id TEXT NOT NULL,
        risk_type TEXT NOT NULL,
        severity INTEGER NOT NULL,
        timestamp TEXT NOT NULL,
        channel_type TEXT NOT NULL,
        redacted_summary TEXT NOT NULL,
        model_version TEXT NOT NULL
    )
    """
    with _conn() as c:
        c.execute(sql)


def store_event(
    child_id: str,
    risk_type: str,
    severity: int,
    timestamp: str,
    channel_type: str,
    redacted_summary: str,
    model_version: str,
) -> str:
    """
    Persist a risk event. redacted_summary must be short/safe; never pass full message_text.
    Returns event_id.
    """
    init_db()
    event_id = str(uuid.uuid4())
    with _conn() as c:
        c.execute(
            """
            INSERT INTO risk_events
            (event_id, child_id, risk_type, severity, timestamp, channel_type, redacted_summary, model_version)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (event_id, child_id, risk_type, severity, timestamp, channel_type, redacted_summary, model_version),
        )
    return event_id

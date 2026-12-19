"""SQLite-backed run history."""
import json
import sqlite3
from pathlib import Path
from typing import Any
from .models import RunRecord

class SQLiteMemory:
    def __init__(self, path: str) -> None:
        self.path = path
        if path != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS runs (
                trace_id TEXT PRIMARY KEY, created_at TEXT NOT NULL,
                status TEXT NOT NULL, record_json TEXT NOT NULL)""")

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.path, timeout=10)
        db.row_factory = sqlite3.Row
        return db

    def save(self, record: RunRecord) -> None:
        with self._connect() as db:
            db.execute("INSERT INTO runs VALUES (?, ?, ?, ?)", (
                record.trace_id, record.created_at.isoformat(), record.status,
                record.model_dump_json()))

    def get(self, trace_id: str) -> RunRecord | None:
        with self._connect() as db:
            row = db.execute("SELECT record_json FROM runs WHERE trace_id = ?",
                             (trace_id,)).fetchone()
        return RunRecord.model_validate_json(row["record_json"]) if row else None

    def recent(self, limit: int = 20) -> list[dict[str, Any]]:
        bounded = max(1, min(limit, 100))
        with self._connect() as db:
            rows = db.execute("SELECT record_json FROM runs ORDER BY created_at DESC LIMIT ?",
                              (bounded,)).fetchall()
        return [json.loads(row["record_json"]) for row in rows]

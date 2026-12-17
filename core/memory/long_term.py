#!/usr/bin/env python3
"""long_term.py — Persistent SQLite key-value long-term memory."""

from contextlib import closing
import sqlite3
import time
from pathlib import Path
from typing import Optional, List, Dict


class LongTermMemory:
    def __init__(self, db_path: Path):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(str(self.db_path))) as conn, conn:
            conn.execute("CREATE TABLE IF NOT EXISTS memories (key TEXT PRIMARY KEY, value TEXT, updated_at REAL)")

    def remember(self, key: str, value: str) -> None:
        with closing(sqlite3.connect(str(self.db_path))) as conn, conn:
            conn.execute("INSERT OR REPLACE INTO memories (key, value, updated_at) VALUES (?, ?, ?)", (key, value, time.time()))

    def recall(self, key: str) -> Optional[str]:
        with closing(sqlite3.connect(str(self.db_path))) as conn, conn:
            row = conn.execute("SELECT value FROM memories WHERE key = ?", (key,)).fetchone()
        return row[0] if row else None

    def list_all(self) -> List[Dict[str, str]]:
        with closing(sqlite3.connect(str(self.db_path))) as conn, conn:
            rows = conn.execute("SELECT key, value FROM memories ORDER BY updated_at DESC").fetchall()
        return [{"key": r[0], "value": r[1]} for r in rows]

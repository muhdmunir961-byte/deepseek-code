#!/usr/bin/env python3
"""database.py — SQLite query helper."""

from contextlib import closing
import sqlite3
from typing import List, Tuple, Any


def query_sqlite(db_path: str, sql: str, params: Tuple[Any, ...] = ()) -> List[Tuple[Any, ...]]:
    with closing(sqlite3.connect(db_path)) as conn, conn:
        return conn.execute(sql, params).fetchall()

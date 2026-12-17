#!/usr/bin/env python3
"""search.py — Session full-text search wrapper."""

from typing import List, Dict, Any
from .storage import SessionStorage


class SessionSearch:
    """Search across persisted session messages."""

    def __init__(self, storage: SessionStorage):
        self.storage = storage

    def query(self, text: str, limit: int = 20) -> List[Dict[str, Any]]:
        return self.storage.search_messages(text, limit=limit)

#!/usr/bin/env python3
"""manager.py — High-level session manager."""

import uuid
from pathlib import Path
from typing import List, Dict, Any, Optional
from .storage import SessionStorage


class SessionManager:
    """Manages active session lifecycle on top of SessionStorage."""

    def __init__(self, sessions_dir: Optional[Path] = None):
        base = Path(sessions_dir) if sessions_dir else Path.home() / ".agentdeep_sessions"
        self.storage = SessionStorage(base / "sessions.db")
        self.active_id: Optional[str] = None

    def new_session(self, title: str = "New Session") -> str:
        sid = uuid.uuid4().hex[:12]
        self.storage.create_session(sid, title=title)
        self.active_id = sid
        return sid

    def append(self, role: str, content: str, session_id: Optional[str] = None) -> None:
        sid = session_id or self.active_id or self.new_session()
        self.storage.add_message(sid, role, content)

    def history(self, session_id: Optional[str] = None) -> List[Dict[str, Any]]:
        sid = session_id or self.active_id
        return self.storage.get_messages(sid) if sid else []

    def list_all(self) -> List[Dict[str, Any]]:
        return self.storage.list_sessions()

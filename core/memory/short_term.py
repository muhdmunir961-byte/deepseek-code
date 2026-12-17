#!/usr/bin/env python3
"""short_term.py — Bounded sliding-window conversation memory."""

from collections import deque
from typing import Deque, Dict, List


class ShortTermMemory:
    def __init__(self, max_items: int = 30):
        self._buf: Deque[Dict[str, str]] = deque(maxlen=max_items)

    def add(self, role: str, content: str) -> None:
        self._buf.append({"role": role, "content": content})

    def recent(self, n: int = 10) -> List[Dict[str, str]]:
        return list(self._buf)[-n:]

    def clear(self) -> None:
        self._buf.clear()

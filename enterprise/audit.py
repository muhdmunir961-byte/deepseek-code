#!/usr/bin/env python3
"""audit.py — Append-only JSONL audit logger."""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Dict, Any, List


class AuditLogger:
    def __init__(self, path: Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def log(self, actor: str, action: str, target: str, metadata: Dict[str, Any] | None = None) -> Dict[str, Any]:
        entry = {"ts": time.time(), "actor": actor, "action": action, "target": target, "metadata": metadata or {}}
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry) + "\n")
        return entry

    def read_all(self) -> List[Dict[str, Any]]:
        if not self.path.exists():
            return []
        return [json.loads(line) for line in self.path.read_text(encoding="utf-8").splitlines() if line.strip()]

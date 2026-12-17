#!/usr/bin/env python3
"""filesystem.py — Safe file read/write/list utilities."""

from pathlib import Path
from typing import List


def read_file(path: str, max_chars: int = 20000) -> str:
    return Path(path).expanduser().read_text(encoding="utf-8", errors="replace")[:max_chars]


def write_file(path: str, content: str) -> int:
    p = Path(path).expanduser()
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
    return len(content)


def list_dir(path: str = ".") -> List[str]:
    p = Path(path).expanduser()
    return sorted(entry.name for entry in p.iterdir())

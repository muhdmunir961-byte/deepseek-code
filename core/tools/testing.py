#!/usr/bin/env python3
"""testing.py — Test discovery helper."""

from pathlib import Path
from typing import List


def discover_tests(root: str = "tests") -> List[str]:
    p = Path(root)
    if not p.exists():
        return []
    return sorted(str(f) for f in p.rglob("test_*.py"))

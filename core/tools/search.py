#!/usr/bin/env python3
"""search.py — Local code search helper."""

from pathlib import Path
from typing import List, Dict


def grep_text(pattern: str, root: str = ".", max_results: int = 50) -> List[Dict[str, object]]:
    results: List[Dict[str, object]] = []
    for path in Path(root).rglob("*"):
        if not path.is_file() or path.stat().st_size > 1_000_000:
            continue
        try:
            for idx, line in enumerate(path.read_text(encoding="utf-8", errors="ignore").splitlines(), start=1):
                if pattern in line:
                    results.append({"file": str(path), "line": idx, "text": line.strip()})
                    if len(results) >= max_results:
                        return results
        except OSError:
            continue
    return results

from __future__ import annotations

"""project_rules.py — Discover and merge DEEPSEEK.md / AGENTS.md / CLAUDE.md project instructions."""

from pathlib import Path
from typing import List, Optional

RULE_FILENAMES = ("DEEPSEEK.md", "AGENTS.md", "CLAUDE.md")


def find_project_rule_files(start_dir: Optional[Path] = None, max_depth: int = 8) -> List[Path]:
    """Walk upward from start_dir to locate project rule files (nearest first)."""
    current = (Path(start_dir) if start_dir else Path.cwd()).resolve()
    found: List[Path] = []
    for _ in range(max_depth):
        for fname in RULE_FILENAMES:
            candidate = current / fname
            if candidate.is_file():
                found.append(candidate)
        if (current / ".git").exists() or current.parent == current:
            break
        current = current.parent
    return found


def load_project_rules(start_dir: Optional[Path] = None, max_chars: int = 12000) -> str:
    """Merge discovered project rule files into a single system-prompt context block."""
    files = find_project_rule_files(start_dir)
    if not files:
        return ""
    sections: List[str] = []
    remaining = max(0, max_chars)
    for path in files:
        if remaining <= 0:
            break
        content = path.read_text(encoding="utf-8", errors="replace").strip()
        if not content:
            continue
        header = f"### Project Rules ({path.name})\n"
        snippet = content[: max(0, remaining - len(header))]
        sections.append(header + snippet)
        remaining -= len(header) + len(snippet) + 2
    return "\n\n".join(sections)

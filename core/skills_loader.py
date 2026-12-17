from __future__ import annotations

"""skills_loader.py — Discover and load SKILL.md modules with YAML frontmatter."""

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional


@dataclass
class SkillSpec:
    """Parsed metadata and body for a SKILL.md file."""

    name: str
    description: str
    body: str
    path: str


def _parse_frontmatter(text: str) -> tuple[Dict[str, str], str]:
    if not text.startswith("---"):
        return {}, text.strip()
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}, text.strip()
    meta: Dict[str, str] = {}
    for line in parts[1].splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip().strip('"').strip("'")
    return meta, parts[2].strip()


def load_skills(skills_dir: Optional[Path] = None) -> List[SkillSpec]:
    """Scan skills_dir recursively for SKILL.md files and return parsed SkillSpec entries."""
    base = Path(skills_dir) if skills_dir else Path("skills")
    if not base.exists():
        return []
    loaded: List[SkillSpec] = []
    for path in sorted(base.rglob("SKILL.md")):
        raw = path.read_text(encoding="utf-8", errors="replace")
        meta, body = _parse_frontmatter(raw)
        name = meta.get("name") or path.parent.name
        desc = meta.get("description", "")
        loaded.append(SkillSpec(name=name, description=desc, body=body, path=str(path)))
    return loaded

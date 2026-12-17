#!/usr/bin/env python3
"""content.py — Structured release note generator."""

from typing import List


def render_release_note(version: str, highlights: List[str]) -> str:
    bullets = "\n".join(f"- {h}" for h in highlights)
    return f"# AgentDeep {version}\n\n{bullets}\n"

#!/usr/bin/env python3
"""nlp_coder.py — Convert natural-language coding goal into structured task steps."""

from typing import List


def plan_from_prompt(goal: str) -> List[str]:
    clean = goal.strip()
    return [
        f"Analyze requirements for: {clean}",
        "Design module interfaces and data models",
        "Implement clean, type-hinted Python code",
        "Add unit tests covering normal and edge cases",
        "Run verification checks and update documentation",
    ]

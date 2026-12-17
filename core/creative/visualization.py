#!/usr/bin/env python3
"""visualization.py — Lightweight terminal bar chart renderer."""

from typing import Dict


def ascii_bar_chart(data: Dict[str, float], width: int = 20) -> str:
    if not data:
        return ""
    peak = max(data.values()) or 1.0
    lines = []
    for label, value in data.items():
        bars = int(round((value / peak) * width))
        lines.append(f"{label:<12} | {'#' * bars} {value}")
    return "\n".join(lines)

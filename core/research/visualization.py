#!/usr/bin/env python3
"""visualization.py — Simple trend direction helper."""

from typing import List


def trend_label(values: List[float]) -> str:
    if len(values) < 2:
        return "flat"
    if values[-1] > values[0]:
        return "upward"
    if values[-1] < values[0]:
        return "downward"
    return "flat"

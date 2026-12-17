#!/usr/bin/env python3
"""optimizer.py — Static performance & maintainability hints."""

import re
from typing import List


def suggest_optimizations(source: str) -> List[str]:
    tips: List[str] = []
    if re.search(r"for\s+\w+\s+in\s+range\(len\(", source):
        tips.append("Prefer enumerate() or direct iteration instead of range(len(...)).")
    if "except:" in source:
        tips.append("Catch specific exception types instead of bare 'except:'.")
    if "+=" in source and "str" in source:
        tips.append("Use ''.join(...) for repeated string concatenation inside loops.")
    return tips

#!/usr/bin/env python3
"""completion.py — Symbol-based local code completion helper."""

import ast
from typing import List


def suggest_completions(source: str, prefix: str) -> List[str]:
    candidates = set()
    try:
        tree = ast.parse(source)
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                candidates.add(node.name)
            elif isinstance(node, ast.Name):
                candidates.add(node.id)
    except SyntaxError:
        pass
    return sorted(c for c in candidates if c.startswith(prefix) and c != prefix)

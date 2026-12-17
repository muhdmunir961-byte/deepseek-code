#!/usr/bin/env python3
"""metrics.py — Lines of code and approximate McCabe cyclomatic complexity."""

import ast
from typing import Dict, Any


def compute_code_metrics(source: str) -> Dict[str, Any]:
    lines = source.splitlines()
    non_empty = [ln for ln in lines if ln.strip() and not ln.strip().startswith("#")]
    complexity = 1
    try:
        tree = ast.parse(source)
        for node in ast.walk(tree):
            if isinstance(node, (ast.If, ast.For, ast.AsyncFor, ast.While, ast.ExceptHandler, ast.With, ast.IfExp)):
                complexity += 1
            elif isinstance(node, ast.BoolOp):
                complexity += max(0, len(node.values) - 1)
        funcs = sum(1 for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)))
        classes = sum(1 for n in ast.walk(tree) if isinstance(n, ast.ClassDef))
    except SyntaxError:
        funcs, classes = 0, 0
    return {
        "total_lines": len(lines),
        "code_lines": len(non_empty),
        "functions": funcs,
        "classes": classes,
        "cyclomatic_complexity": complexity,
    }

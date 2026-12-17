#!/usr/bin/env python3
"""ast_tools.py — Quick Python AST symbol extraction."""

import ast
from typing import Dict, List


def parse_python_symbols(source: str) -> Dict[str, List[str]]:
    tree = ast.parse(source)
    classes = [n.name for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]
    functions = [n.name for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    return {"classes": sorted(classes), "functions": sorted(functions)}

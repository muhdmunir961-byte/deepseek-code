#!/usr/bin/env python3
"""sandbox.py — Safe literal/expression evaluator without full Python builtins."""

import ast
from typing import Any


def run_restricted_expr(expr: str) -> Any:
    """Safely evaluate Python literal expressions only (no arbitrary code execution)."""
    return ast.literal_eval(expr)

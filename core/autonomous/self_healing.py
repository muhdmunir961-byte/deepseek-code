#!/usr/bin/env python3
"""self_healing.py — Diagnostic hints for common Python errors."""

import ast
from typing import Dict, Any


def diagnose_python_error(source: str) -> Dict[str, Any]:
    try:
        ast.parse(source)
        return {"ok": True, "issue": None, "suggestion": "No syntax errors detected."}
    except SyntaxError as exc:
        hint = "Check closing parentheses, brackets, quotes, or missing colon."
        return {"ok": False, "issue": f"SyntaxError at line {exc.lineno}: {exc.msg}", "suggestion": hint}

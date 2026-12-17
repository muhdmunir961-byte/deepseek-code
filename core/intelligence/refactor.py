#!/usr/bin/env python3
"""refactor.py — Safe identifier rename and extract-function helpers."""

import re


def rename_identifier(source: str, old_name: str, new_name: str) -> str:
    """Rename whole-word identifier occurrences safely."""
    pattern = re.compile(rf"\b{re.escape(old_name)}\b")
    return pattern.sub(new_name, source)


def extract_lines_to_function(source: str, start_line: int, end_line: int, func_name: str) -> str:
    """Wrap a 1-indexed line slice into a helper function and replace it with a call."""
    lines = source.splitlines()
    s = max(0, start_line - 1)
    e = min(len(lines), end_line)
    extracted = lines[s:e]
    body = "\n".join(f"    {ln}" for ln in extracted) or "    pass"
    new_func = f"def {func_name}():\n{body}\n\n"
    remaining = lines[:s] + [f"{func_name}()"] + lines[e:]
    return new_func + "\n".join(remaining)

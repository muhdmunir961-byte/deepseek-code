#!/usr/bin/env python3
"""git.py — Thin Git helper."""

from .shell import run_command


def git_status(cwd: str = ".") -> str:
    res = run_command("git status --short", cwd=cwd, timeout=15)
    return res["stdout"].strip() if res["returncode"] == 0 else res["stderr"].strip()

#!/usr/bin/env python3
"""shell.py — Subprocess command runner with timeout."""

import subprocess
from typing import Dict, Any


def run_command(cmd: str, cwd: str = ".", timeout: int = 30) -> Dict[str, Any]:
    try:
        proc = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True, timeout=timeout)
        return {"returncode": proc.returncode, "stdout": proc.stdout, "stderr": proc.stderr}
    except subprocess.TimeoutExpired:
        return {"returncode": -1, "stdout": "", "stderr": f"Timeout after {timeout}s"}
    except Exception as exc:
        return {"returncode": -1, "stdout": "", "stderr": str(exc)}

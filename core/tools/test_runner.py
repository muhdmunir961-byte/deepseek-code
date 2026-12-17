from __future__ import annotations

"""test_runner.py — Structured test execution helper for autonomous test-fix loops."""

import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional

_RAN_RE = re.compile(r"Ran\s+(\d+)\s+test")
_FAIL_NAME_RE = re.compile(r"^(?:FAIL|ERROR):\s+(.+)$", re.MULTILINE)


@dataclass
class TestRunResult:
    """Structured outcome from running the project's test suite."""

    passed: bool
    returncode: int
    ran_count: int
    failures: List[str] = field(default_factory=list)
    output: str = ""


def run_unittest_suite(
    cwd: Optional[Path] = None,
    test_dir: str = "tests",
    pattern: str = "test_*.py",
    timeout: int = 60,
) -> TestRunResult:
    """Execute unittest discovery and return structured pass/fail diagnostics."""
    workdir = str((Path(cwd) if cwd else Path.cwd()).resolve())
    cmd = [sys.executable, "-m", "unittest", "discover", "-s", test_dir, "-p", pattern, "-v"]
    try:
        proc = subprocess.run(
            cmd,
            cwd=workdir,
            capture_output=True,
            text=True,
            timeout=timeout,
            encoding="utf-8",
            errors="replace",
        )
    except subprocess.TimeoutExpired:
        return TestRunResult(passed=False, returncode=-1, ran_count=0, failures=["TIMEOUT"], output=f"Timed out after {timeout}s")

    combined = (proc.stdout + "\n" + proc.stderr).strip()
    ran_match = _RAN_RE.search(combined)
    ran_count = int(ran_match.group(1)) if ran_match else 0
    failures = [m.strip() for m in _FAIL_NAME_RE.findall(combined)]
    return TestRunResult(
        passed=(proc.returncode == 0),
        returncode=proc.returncode,
        ran_count=ran_count,
        failures=failures,
        output=combined[:12000],
    )

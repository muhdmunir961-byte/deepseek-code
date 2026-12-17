from __future__ import annotations

"""git_checkpoint.py — Safe Git diff summary, checkpoint stash, and revert helpers."""

import subprocess
from pathlib import Path
from typing import Dict, List, Optional


def _run_git(args: List[str], cwd: Optional[Path] = None, timeout: int = 15) -> subprocess.CompletedProcess[str]:
    workdir = str((Path(cwd) if cwd else Path.cwd()).resolve())
    return subprocess.run(
        ["git", *args],
        cwd=workdir,
        capture_output=True,
        text=True,
        timeout=timeout,
        encoding="utf-8",
        errors="replace",
    )


def diff_stat(cwd: Optional[Path] = None) -> str:
    """Return compact git diff --stat output."""
    res = _run_git(["diff", "--stat"], cwd=cwd)
    return res.stdout.strip() if res.returncode == 0 else res.stderr.strip()


def create_checkpoint(label: str = "deepseek-checkpoint", cwd: Optional[Path] = None) -> Dict[str, object]:
    """Create a named non-destructive git stash snapshot when dirty changes exist."""
    status = _run_git(["status", "--porcelain"], cwd=cwd)
    if status.returncode != 0:
        return {"created": False, "message": status.stderr.strip() or "Not a git repository."}
    if not status.stdout.strip():
        return {"created": False, "message": "Working tree clean; no checkpoint needed."}
    res = _run_git(["stash", "push", "--include-untracked", "-m", label], cwd=cwd)
    if res.returncode != 0:
        return {"created": False, "message": res.stderr.strip()}
    # Immediately re-apply so working tree keeps the edits while stash remains saved
    apply_res = _run_git(["stash", "apply", "stash@{0}"], cwd=cwd)
    return {
        "created": True,
        "label": label,
        "message": res.stdout.strip(),
        "reapplied": apply_res.returncode == 0,
    }


def list_checkpoints(cwd: Optional[Path] = None) -> List[str]:
    """List saved git stash entries."""
    res = _run_git(["stash", "list"], cwd=cwd)
    if res.returncode != 0 or not res.stdout.strip():
        return []
    return res.stdout.strip().splitlines()

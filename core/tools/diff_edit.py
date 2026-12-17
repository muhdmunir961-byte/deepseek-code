from __future__ import annotations

"""diff_edit.py — Unified diff preview, safe file patching, and in-memory undo stack."""

import difflib
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple


@dataclass
class EditResult:
    """Result returned after previewing or applying a file edit."""

    path: str
    applied: bool
    diff: str
    message: str


class DiffEditor:
    """Preview unified diffs, apply safe edits, and restore previous file contents."""

    def __init__(self) -> None:
        self._undo_stack: List[Tuple[Path, Optional[str]]] = []

    @staticmethod
    def preview_diff(path: Path, new_content: str) -> str:
        """Return unified diff between existing file content (if any) and new content."""
        old_text = path.read_text(encoding="utf-8", errors="replace") if path.exists() else ""
        old_lines = old_text.splitlines(keepends=True)
        new_lines = new_content.splitlines(keepends=True)
        diff_lines = difflib.unified_diff(
            old_lines,
            new_lines,
            fromfile=f"a/{path.name}",
            tofile=f"b/{path.name}",
        )
        return "".join(diff_lines)

    def apply_write(self, path: Path, new_content: str, dry_run: bool = False) -> EditResult:
        """Write new content to path while recording an undo snapshot."""
        target = Path(path).expanduser()
        diff_text = self.preview_diff(target, new_content)
        if dry_run:
            return EditResult(path=str(target), applied=False, diff=diff_text, message="Dry run preview only.")
        previous: Optional[str] = target.read_text(encoding="utf-8", errors="replace") if target.exists() else None
        self._undo_stack.append((target, previous))
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(new_content, encoding="utf-8")
        return EditResult(path=str(target), applied=True, diff=diff_text, message=f"Updated {target}")

    def apply_replace(
        self,
        path: Path,
        old: str,
        new: str,
        replace_all: bool = False,
        dry_run: bool = False,
    ) -> EditResult:
        """Replace substring inside an existing file with diff preview and undo support."""
        target = Path(path).expanduser()
        if not target.is_file():
            return EditResult(path=str(target), applied=False, diff="", message=f"File not found: {target}")
        current = target.read_text(encoding="utf-8", errors="replace")
        if old not in current:
            return EditResult(path=str(target), applied=False, diff="", message="Target snippet not found in file.")
        updated = current.replace(old, new) if replace_all else current.replace(old, new, 1)
        return self.apply_write(target, updated, dry_run=dry_run)

    def undo(self) -> Dict[str, object]:
        """Revert the most recent edit applied through this editor."""
        if not self._undo_stack:
            return {"undone": False, "path": None, "message": "Undo stack is empty."}
        target, previous = self._undo_stack.pop()
        if previous is None:
            if target.exists():
                target.unlink()
            return {"undone": True, "path": str(target), "message": f"Removed newly created file {target}"}
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(previous, encoding="utf-8")
        return {"undone": True, "path": str(target), "message": f"Restored {target}"}

    def undo_depth(self) -> int:
        """Return number of stored undo snapshots."""
        return len(self._undo_stack)

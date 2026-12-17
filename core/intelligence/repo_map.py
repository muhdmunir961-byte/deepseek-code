from __future__ import annotations

"""repo_map.py — Compact AST-based repository map generator respecting ignored directories."""

import ast
from pathlib import Path
from typing import Dict, List, Optional, Set

SKIP_DIRS: Set[str] = {
    ".git",
    "__pycache__",
    "node_modules",
    ".venv",
    "venv",
    "dist",
    "build",
    ".mypy_cache",
    ".pytest_cache",
    ".idea",
    ".vscode",
}


def _extract_python_outline(path: Path) -> Dict[str, List[str]]:
    try:
        source = path.read_text(encoding="utf-8", errors="replace")
        tree = ast.parse(source)
    except (OSError, SyntaxError):
        return {"classes": [], "functions": []}
    classes = sorted(n.name for n in tree.body if isinstance(n, ast.ClassDef))
    funcs = sorted(n.name for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)))
    return {"classes": classes, "functions": funcs}


def build_repo_map(
    root: Optional[Path] = None,
    max_files: int = 120,
    max_chars: int = 8000,
) -> str:
    """Build a compact repository file and top-level Python symbol outline."""
    base = (Path(root) if root else Path.cwd()).resolve()
    lines: List[str] = []
    count = 0

    for path in sorted(base.rglob("*")):
        if any(part in SKIP_DIRS for part in path.relative_to(base).parts):
            continue
        if not path.is_file():
            continue
        rel = path.relative_to(base).as_posix()
        if path.suffix == ".py":
            outline = _extract_python_outline(path)
            tags: List[str] = []
            if outline["classes"]:
                tags.append(f"classes: {', '.join(outline['classes'][:8])}")
            if outline["functions"]:
                tags.append(f"funcs: {', '.join(outline['functions'][:8])}")
            suffix = f" ({'; '.join(tags)})" if tags else ""
            lines.append(f"- {rel}{suffix}")
        else:
            lines.append(f"- {rel}")
        count += 1
        if count >= max_files:
            lines.append("... (truncated)")
            break

    result = "\n".join(lines)
    return result[:max_chars]

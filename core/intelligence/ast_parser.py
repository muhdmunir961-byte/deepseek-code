#!/usr/bin/env python3
"""ast_parser.py — Multi-language outline parser (full AST for Python, regex outline for JS/TS/Java/C++)."""

import ast
import re
from typing import Dict, List


class ASTParser:
    """Parse structural symbols across Python, JavaScript, TypeScript, Java, and C++."""

    def parse(self, source: str, language: str = "python") -> Dict[str, List[str]]:
        lang = language.lower()
        if lang in ("python", "py"):
            tree = ast.parse(source)
            return {
                "classes": sorted(n.name for n in ast.walk(tree) if isinstance(n, ast.ClassDef)),
                "functions": sorted(n.name for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))),
                "imports": sorted(
                    n.module or "" if isinstance(n, ast.ImportFrom) else alias.name
                    for n in ast.walk(tree)
                    if isinstance(n, (ast.Import, ast.ImportFrom))
                    for alias in (n.names if isinstance(n, ast.Import) else [None])
                ),
            }
        classes = sorted(set(re.findall(r"\bclass\s+([A-Za-z_]\w*)", source)))
        funcs = sorted(set(re.findall(r"\b(?:function|def|void|int|public|private|protected)\s+([A-Za-z_]\w*)\s*\(", source)))
        return {"classes": classes, "functions": funcs, "imports": []}

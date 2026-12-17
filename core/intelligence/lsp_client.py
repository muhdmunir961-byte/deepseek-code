#!/usr/bin/env python3
"""lsp_client.py — Lightweight LSP diagnostic/completion interface."""

import shutil
from dataclasses import dataclass
from typing import List, Dict, Any


@dataclass
class Diagnostic:
    line: int
    column: int
    severity: str
    message: str


class LSPClient:
    """Checks installed language servers and provides AST-backed Python diagnostics."""

    SERVERS = {"python": "pylsp", "javascript": "typescript-language-server", "typescript": "typescript-language-server"}

    def available_servers(self) -> Dict[str, bool]:
        return {lang: shutil.which(bin_name) is not None for lang, bin_name in self.SERVERS.items()}

    def diagnostics_python(self, source: str) -> List[Diagnostic]:
        import ast
        try:
            ast.parse(source)
            return []
        except SyntaxError as exc:
            return [Diagnostic(line=exc.lineno or 1, column=exc.offset or 0, severity="error", message=exc.msg)]

    def completion_stub(self, prefix: str, symbols: List[str]) -> List[Dict[str, Any]]:
        return [{"label": s, "kind": "symbol"} for s in symbols if s.startswith(prefix)]

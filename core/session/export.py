#!/usr/bin/env python3
"""export.py — Export sessions to JSON, Markdown, or HTML."""

import html
import json
from typing import List, Dict, Any


def export_session(messages: List[Dict[str, Any]], fmt: str = "markdown", title: str = "AgentDeep Session") -> str:
    """Serialize session messages into requested format."""
    fmt = fmt.lower()
    if fmt == "json":
        return json.dumps({"title": title, "messages": messages}, indent=2, ensure_ascii=False)
    if fmt == "html":
        items = "".join(
            f"<section><strong>{html.escape(m.get('role',''))}</strong><pre>{html.escape(m.get('content',''))}</pre></section>"
            for m in messages
        )
        return f"<!doctype html><html><head><meta charset='utf-8'><title>{html.escape(title)}</title></head><body><h1>{html.escape(title)}</h1>{items}</body></html>"
    lines = [f"# {title}", ""]
    for m in messages:
        lines.append(f"## {m.get('role', 'user').title()}")
        lines.append(m.get("content", ""))
        lines.append("")
    return "\n".join(lines)

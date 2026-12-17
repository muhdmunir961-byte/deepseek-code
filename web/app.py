#!/usr/bin/env python3
"""app.py — Lightweight HTML dashboard renderer with HTML escaping."""

import html
from core.version import get_version, list_versions


def render_dashboard_html() -> str:
    """Render an escaped HTML status dashboard for AgentDeep v18–v30."""
    rows = "".join(
        f"<tr><td>v{v.major}</td><td>{html.escape(v.codename)}</td><td>{html.escape(v.title)}</td></tr>"
        for v in list_versions()
    )
    ver = html.escape(get_version())
    return (
        "<!doctype html><html><head><meta charset='utf-8'>"
        f"<title>AgentDeep v{ver}</title>"
        "<style>body{font-family:sans-serif;max-width:900px;margin:2rem auto;padding:0 1rem}"
        "table{width:100%;border-collapse:collapse}th,td{border:1px solid #ddd;padding:8px;text-align:left}</style>"
        f"</head><body><h1>AgentDeep v{ver}</h1>"
        f"<table><thead><tr><th>Version</th><th>Codename</th><th>Focus</th></tr></thead><tbody>{rows}</tbody></table>"
        "</body></html>"
    )

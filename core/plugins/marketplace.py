#!/usr/bin/env python3
"""marketplace.py — Local catalog stub for AgentDeep plugins."""

from typing import List, Dict


CATALOG: List[Dict[str, str]] = [
    {"id": "mcp-git", "version": "1.0.0", "description": "Git workflow MCP bridge"},
    {"id": "slack-notify", "version": "1.2.0", "description": "Slack alert integration"},
    {"id": "jira-sync", "version": "0.9.0", "description": "Jira/Linear issue synchronization"},
]


class MarketplaceClient:
    def search(self, query: str = "") -> List[Dict[str, str]]:
        q = query.lower().strip()
        if not q:
            return list(CATALOG)
        return [p for p in CATALOG if q in p["id"].lower() or q in p["description"].lower()]

#!/usr/bin/env python3
"""mcp.py — Minimal JSON-RPC 2.0 Model Context Protocol (MCP) server router."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Dict


@dataclass
class MCPMessage:
    method: str
    params: Dict[str, Any] = field(default_factory=dict)
    id: str | int = 1


class MCPServer:
    def __init__(self):
        self._handlers: Dict[str, Callable[[Dict[str, Any]], Any]] = {}

    def register_tool(self, name: str, handler: Callable[[Dict[str, Any]], Any]) -> None:
        self._handlers[name] = handler

    def handle(self, msg: MCPMessage) -> Dict[str, Any]:
        if msg.method == "tools/list":
            return {"jsonrpc": "2.0", "id": msg.id, "result": {"tools": sorted(self._handlers.keys())}}
        if msg.method == "tools/call":
            tool_name = str(msg.params.get("name", ""))
            args = msg.params.get("arguments", {})
            handler = self._handlers.get(tool_name)
            if not handler:
                return {"jsonrpc": "2.0", "id": msg.id, "error": {"code": -32601, "message": f"Unknown tool: {tool_name}"}}
            return {"jsonrpc": "2.0", "id": msg.id, "result": handler(args)}
        return {"jsonrpc": "2.0", "id": msg.id, "error": {"code": -32601, "message": f"Method not found: {msg.method}"}}

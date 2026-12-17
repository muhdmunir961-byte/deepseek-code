from __future__ import annotations

"""mcp_stdio.py — Async JSON-RPC 2.0 MCP client over stdio subprocess transport."""

import asyncio
import json
from typing import Any, Dict, List, Optional


class MCPStdioClient:
    """Connects to an external MCP server executable over line-delimited JSON-RPC stdio."""

    def __init__(self, command: List[str], timeout: float = 15.0) -> None:
        if not command:
            raise ValueError("MCP server command must not be empty.")
        self.command = list(command)
        self.timeout = float(timeout)
        self._proc: Optional[asyncio.subprocess.Process] = None
        self._next_id = 1

    async def start(self) -> None:
        """Spawn the MCP server subprocess."""
        if self._proc is not None and self._proc.returncode is None:
            return
        self._proc = await asyncio.create_subprocess_exec(
            *self.command,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )

    async def request(self, method: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Send one JSON-RPC 2.0 request and wait for its single-line JSON response."""
        if self._proc is None or self._proc.stdin is None or self._proc.stdout is None:
            raise RuntimeError("MCP stdio client is not started.")
        req_id = self._next_id
        self._next_id += 1
        payload = {
            "jsonrpc": "2.0",
            "id": req_id,
            "method": method,
            "params": params or {},
        }
        line = (json.dumps(payload) + "\n").encode("utf-8")
        self._proc.stdin.write(line)
        await self._proc.stdin.drain()
        raw = await asyncio.wait_for(self._proc.stdout.readline(), timeout=self.timeout)
        if not raw:
            raise RuntimeError("MCP server closed stdout unexpectedly.")
        return json.loads(raw.decode("utf-8"))

    async def list_tools(self) -> List[Dict[str, Any]]:
        """Query available tools exposed by the connected MCP server."""
        resp = await self.request("tools/list")
        result = resp.get("result", {})
        tools = result.get("tools", []) if isinstance(result, dict) else []
        return tools if isinstance(tools, list) else []

    async def call_tool(self, name: str, arguments: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Invoke a named tool on the connected MCP server."""
        return await self.request("tools/call", {"name": name, "arguments": arguments or {}})

    async def close(self) -> None:
        """Terminate the MCP subprocess cleanly."""
        if self._proc is None:
            return
        try:
            if self._proc.stdin is not None:
                self._proc.stdin.close()
            if self._proc.returncode is None:
                self._proc.terminate()
                await asyncio.wait_for(self._proc.wait(), timeout=3.0)
        except Exception:
            if self._proc.returncode is None:
                self._proc.kill()
                await self._proc.wait()
        finally:
            self._proc = None

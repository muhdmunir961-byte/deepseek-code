from __future__ import annotations

"""lsp_jsonrpc.py — Content-Length framed async JSON-RPC 2.0 LSP client over stdio."""

import asyncio
import json
from typing import Any, Dict, List, Optional


def encode_lsp_message(payload: Dict[str, Any]) -> bytes:
    """Encode a JSON-RPC object with an LSP Content-Length header."""
    body = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    header = f"Content-Length: {len(body)}\r\n\r\n".encode("ascii")
    return header + body


class LSPJsonRpcClient:
    """Async LSP client speaking standard Content-Length framed JSON-RPC over stdio."""

    def __init__(self, command: List[str], timeout: float = 10.0) -> None:
        if not command:
            raise ValueError("LSP server command must not be empty.")
        self.command = list(command)
        self.timeout = float(timeout)
        self._proc: Optional[asyncio.subprocess.Process] = None
        self._next_id = 1

    async def start(self) -> None:
        """Launch the language server subprocess."""
        if self._proc is not None and self._proc.returncode is None:
            return
        self._proc = await asyncio.create_subprocess_exec(
            *self.command,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )

    async def _read_message(self) -> Dict[str, Any]:
        if self._proc is None or self._proc.stdout is None:
            raise RuntimeError("LSP client not started.")
        content_length = 0
        while True:
            header_line = await asyncio.wait_for(self._proc.stdout.readline(), timeout=self.timeout)
            if not header_line:
                raise RuntimeError("LSP server closed stdout unexpectedly.")
            decoded = header_line.decode("ascii", errors="ignore").strip()
            if not decoded:
                break
            if decoded.lower().startswith("content-length:"):
                content_length = int(decoded.split(":", 1)[1].strip())
        if content_length <= 0:
            raise RuntimeError("Invalid LSP Content-Length header.")
        body = await asyncio.wait_for(self._proc.stdout.readexactly(content_length), timeout=self.timeout)
        return json.loads(body.decode("utf-8"))

    async def request(self, method: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Send an LSP JSON-RPC request and read the framed response."""
        if self._proc is None or self._proc.stdin is None:
            raise RuntimeError("LSP client not started.")
        req_id = self._next_id
        self._next_id += 1
        frame = encode_lsp_message({"jsonrpc": "2.0", "id": req_id, "method": method, "params": params or {}})
        self._proc.stdin.write(frame)
        await self._proc.stdin.drain()
        return await self._read_message()

    async def initialize(self, root_uri: str) -> Dict[str, Any]:
        """Send standard LSP initialize request."""
        return await self.request("initialize", {"processId": None, "rootUri": root_uri, "capabilities": {}})

    async def close(self) -> None:
        """Shut down the language server subprocess cleanly."""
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

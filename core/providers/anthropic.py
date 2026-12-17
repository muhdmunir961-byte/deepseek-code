#!/usr/bin/env python3
"""anthropic.py — Anthropic (Claude) async HTTP & SSE streaming provider."""

import asyncio
import json
from typing import AsyncGenerator, Dict, Any, List, Optional

try:
    import aiohttp  # type: ignore
except ImportError:
    aiohttp = None  # type: ignore

from .base import BaseProvider, ProviderConfig, StreamChunk


class AnthropicProvider(BaseProvider):
    """Anthropic Messages API provider with aiohttp SSE streaming, retries, and timeouts."""

    DEFAULT_BASE_URL = "https://api.anthropic.com/v1"
    ANTHROPIC_VERSION = "2023-06-01"
    FALLBACK_MODELS = [
        "claude-3-opus-20240229",
        "claude-3-sonnet-20240229",
        "claude-3-haiku-20240307",
        "claude-3-5-sonnet-20241022",
    ]

    def __init__(self, config: Optional[ProviderConfig] = None):
        cfg = config or ProviderConfig(
            name="anthropic",
            model="claude-3-sonnet-20240229",
            base_url=self.DEFAULT_BASE_URL,
        )
        if not cfg.base_url:
            cfg.base_url = self.DEFAULT_BASE_URL
        super().__init__(cfg)

    def _headers(self) -> Dict[str, str]:
        return {
            "x-api-key": self.config.api_key or "",
            "anthropic-version": self.ANTHROPIC_VERSION,
            "content-type": "application/json",
            "accept": "text/event-stream",
        }

    async def initialize(self) -> bool:
        if not self.config.api_key:
            self._ready = False
            return False
        self._ready = aiohttp is not None
        return self._ready

    async def _request_with_retry(
        self, method: str, url: str, payload: Optional[Dict[str, Any]] = None
    ) -> Optional[Dict[str, Any]]:
        if aiohttp is None:
            return None
        timeout = aiohttp.ClientTimeout(total=self.config.timeout)
        last_err: Optional[Exception] = None
        for attempt in range(max(1, self.config.max_retries)):
            try:
                async with aiohttp.ClientSession(timeout=timeout) as session:
                    async with session.request(method, url, headers=self._headers(), json=payload) as resp:
                        if resp.status == 200:
                            return await resp.json()
                        text = await resp.text()
                        if resp.status in (429, 500, 502, 503, 529) and attempt < self.config.max_retries - 1:
                            await asyncio.sleep(2 ** attempt)
                            continue
                        raise RuntimeError(f"HTTP {resp.status}: {text[:300]}")
            except (aiohttp.ClientError, asyncio.TimeoutError) as exc:
                last_err = exc
                if attempt < self.config.max_retries - 1:
                    await asyncio.sleep(2 ** attempt)
                    continue
        if last_err:
            raise last_err
        return None

    async def ask(self, prompt: str, **kw: Any) -> AsyncGenerator[StreamChunk, None]:
        """Stream response chunks from Anthropic /v1/messages via SSE."""
        if not self.config.api_key:
            yield StreamChunk(type="error", content="Anthropic API key is not configured.")
            return
        if aiohttp is None:
            yield StreamChunk(type="error", content="aiohttp is not installed. Run: pip install aiohttp")
            return

        url = f"{(self.config.base_url or self.DEFAULT_BASE_URL).rstrip('/')}/messages"
        payload: Dict[str, Any] = {
            "model": kw.get("model", self.config.model),
            "max_tokens": int(kw.get("max_tokens", 4096)),
            "stream": True,
            "messages": [{"role": "user", "content": prompt}],
        }
        if kw.get("system"):
            payload["system"] = str(kw["system"])

        timeout = aiohttp.ClientTimeout(total=self.config.timeout)
        for attempt in range(max(1, self.config.max_retries)):
            full_text: List[str] = []
            try:
                async with aiohttp.ClientSession(timeout=timeout) as session:
                    async with session.post(url, headers=self._headers(), json=payload) as resp:
                        if resp.status != 200:
                            err_body = await resp.text()
                            if resp.status in (429, 500, 502, 503, 529) and attempt < self.config.max_retries - 1:
                                await asyncio.sleep(2 ** attempt)
                                continue
                            yield StreamChunk(type="error", content=f"Anthropic HTTP {resp.status}: {err_body[:300]}")
                            return

                        async for raw_line in resp.content:
                            line = raw_line.decode("utf-8", errors="ignore").strip()
                            if not line.startswith("data:"):
                                continue
                            data_str = line[5:].strip()
                            if not data_str or data_str == "[DONE]":
                                continue
                            try:
                                event = json.loads(data_str)
                            except json.JSONDecodeError:
                                continue
                            etype = event.get("type", "")
                            if etype == "content_block_delta":
                                delta = event.get("delta", {})
                                if delta.get("type") == "text_delta" and delta.get("text"):
                                    piece = str(delta["text"])
                                    full_text.append(piece)
                                    yield StreamChunk(type="delta", content=piece)
                            elif etype == "error":
                                yield StreamChunk(type="error", content=str(event.get("error", event)))
                                return

                yield StreamChunk(
                    type="final",
                    content="".join(full_text),
                    metadata={"provider": self.name, "model": payload["model"]},
                )
                return
            except (aiohttp.ClientError, asyncio.TimeoutError) as exc:
                if attempt < self.config.max_retries - 1:
                    await asyncio.sleep(2 ** attempt)
                    continue
                yield StreamChunk(type="error", content=f"Anthropic request failed: {exc}")
                return

    async def health_check(self) -> Dict[str, Any]:
        ok = bool(self.config.api_key) and aiohttp is not None
        detail = "configured" if ok else ("missing aiohttp" if aiohttp is None else "missing api_key")
        if ok:
            try:
                url = f"{(self.config.base_url or self.DEFAULT_BASE_URL).rstrip('/')}/models"
                await self._request_with_retry("GET", url)
                detail = "reachable"
            except Exception as exc:
                ok = False
                detail = str(exc)
        return {"provider": self.name, "model": self.config.model, "ready": ok, "detail": detail}

    async def list_models(self) -> List[str]:
        if not self.config.api_key or aiohttp is None:
            return list(self.FALLBACK_MODELS)
        try:
            url = f"{(self.config.base_url or self.DEFAULT_BASE_URL).rstrip('/')}/models"
            data = await self._request_with_retry("GET", url)
            if isinstance(data, dict) and isinstance(data.get("data"), list):
                ids = [str(m["id"]) for m in data["data"] if isinstance(m, dict) and "id" in m]
                if ids:
                    return ids
        except Exception:
            pass
        return list(self.FALLBACK_MODELS)

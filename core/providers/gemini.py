#!/usr/bin/env python3
"""gemini.py — Google Gemini async HTTP & SSE streaming provider."""

import asyncio
import json
from typing import AsyncGenerator, Dict, Any, List, Optional

try:
    import aiohttp  # type: ignore
except ImportError:
    aiohttp = None  # type: ignore

from .base import BaseProvider, ProviderConfig, StreamChunk


class GeminiProvider(BaseProvider):
    """Google Gemini REST API provider with aiohttp SSE streaming, retries, and timeouts."""

    DEFAULT_BASE_URL = "https://generativelanguage.googleapis.com/v1beta"
    FALLBACK_MODELS = [
        "gemini-2.5-flash",
        "gemini-2.5-pro",
        "gemini-pro",
        "gemini-pro-vision",
    ]

    def __init__(self, config: Optional[ProviderConfig] = None):
        cfg = config or ProviderConfig(
            name="gemini",
            model="gemini-2.5-flash",
            base_url=self.DEFAULT_BASE_URL,
        )
        if not cfg.base_url:
            cfg.base_url = self.DEFAULT_BASE_URL
        super().__init__(cfg)

    def _base(self) -> str:
        return (self.config.base_url or self.DEFAULT_BASE_URL).rstrip("/")

    async def initialize(self) -> bool:
        if not self.config.api_key:
            self._ready = False
            return False
        self._ready = aiohttp is not None
        return self._ready

    async def _get_json(self, url: str) -> Optional[Dict[str, Any]]:
        if aiohttp is None:
            return None
        timeout = aiohttp.ClientTimeout(total=self.config.timeout)
        last_err: Optional[Exception] = None
        for attempt in range(max(1, self.config.max_retries)):
            try:
                async with aiohttp.ClientSession(timeout=timeout) as session:
                    async with session.get(url) as resp:
                        if resp.status == 200:
                            return await resp.json()
                        text = await resp.text()
                        if resp.status in (429, 500, 502, 503) and attempt < self.config.max_retries - 1:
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
        """Stream response chunks from Gemini streamGenerateContent?alt=sse."""
        if not self.config.api_key:
            yield StreamChunk(type="error", content="Gemini API key is not configured.")
            return
        if aiohttp is None:
            yield StreamChunk(type="error", content="aiohttp is not installed. Run: pip install aiohttp")
            return

        model = kw.get("model", self.config.model)
        url = f"{self._base()}/models/{model}:streamGenerateContent?alt=sse&key={self.config.api_key}"
        payload: Dict[str, Any] = {
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        }
        if kw.get("system"):
            payload["systemInstruction"] = {"parts": [{"text": str(kw["system"])}]}

        timeout = aiohttp.ClientTimeout(total=self.config.timeout)
        for attempt in range(max(1, self.config.max_retries)):
            full_text: List[str] = []
            try:
                async with aiohttp.ClientSession(timeout=timeout) as session:
                    async with session.post(url, json=payload, headers={"content-type": "application/json"}) as resp:
                        if resp.status != 200:
                            err_body = await resp.text()
                            if resp.status in (429, 500, 502, 503) and attempt < self.config.max_retries - 1:
                                await asyncio.sleep(2 ** attempt)
                                continue
                            yield StreamChunk(type="error", content=f"Gemini HTTP {resp.status}: {err_body[:300]}")
                            return

                        async for raw_line in resp.content:
                            line = raw_line.decode("utf-8", errors="ignore").strip()
                            if not line.startswith("data:"):
                                continue
                            data_str = line[5:].strip()
                            if not data_str:
                                continue
                            try:
                                event = json.loads(data_str)
                            except json.JSONDecodeError:
                                continue
                            for cand in event.get("candidates", []):
                                parts = cand.get("content", {}).get("parts", [])
                                for part in parts:
                                    text = part.get("text")
                                    if text:
                                        full_text.append(str(text))
                                        yield StreamChunk(type="delta", content=str(text))

                yield StreamChunk(
                    type="final",
                    content="".join(full_text),
                    metadata={"provider": self.name, "model": model},
                )
                return
            except (aiohttp.ClientError, asyncio.TimeoutError) as exc:
                if attempt < self.config.max_retries - 1:
                    await asyncio.sleep(2 ** attempt)
                    continue
                yield StreamChunk(type="error", content=f"Gemini request failed: {exc}")
                return

    async def health_check(self) -> Dict[str, Any]:
        ok = bool(self.config.api_key) and aiohttp is not None
        detail = "configured" if ok else ("missing aiohttp" if aiohttp is None else "missing api_key")
        if ok:
            try:
                await self._get_json(f"{self._base()}/models?key={self.config.api_key}")
                detail = "reachable"
            except Exception as exc:
                ok = False
                detail = str(exc)
        return {"provider": self.name, "model": self.config.model, "ready": ok, "detail": detail}

    async def list_models(self) -> List[str]:
        if not self.config.api_key or aiohttp is None:
            return list(self.FALLBACK_MODELS)
        try:
            data = await self._get_json(f"{self._base()}/models?key={self.config.api_key}")
            if isinstance(data, dict) and isinstance(data.get("models"), list):
                names = [str(m["name"]).replace("models/", "") for m in data["models"] if isinstance(m, dict) and "name" in m]
                if names:
                    return names
        except Exception:
            pass
        return list(self.FALLBACK_MODELS)

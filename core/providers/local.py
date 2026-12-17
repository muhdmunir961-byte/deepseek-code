#!/usr/bin/env python3
"""local.py — Ollama local LLM async HTTP & NDJSON streaming provider."""

import asyncio
import json
from typing import AsyncGenerator, Dict, Any, List, Optional

try:
    import aiohttp  # type: ignore
except ImportError:
    aiohttp = None  # type: ignore

from .base import BaseProvider, ProviderConfig, StreamChunk


class LocalOllamaProvider(BaseProvider):
    """Ollama local REST API provider (/api/chat, /api/generate, /api/tags)."""

    DEFAULT_BASE_URL = "http://localhost:11434"
    FALLBACK_MODELS = ["llama2", "mistral", "codellama", "qwen2.5-coder:7b"]

    def __init__(self, config: Optional[ProviderConfig] = None):
        cfg = config or ProviderConfig(
            name="local",
            model="codellama",
            base_url=self.DEFAULT_BASE_URL,
        )
        if not cfg.base_url:
            cfg.base_url = self.DEFAULT_BASE_URL
        super().__init__(cfg)

    def _base(self) -> str:
        return (self.config.base_url or self.DEFAULT_BASE_URL).rstrip("/")

    async def initialize(self) -> bool:
        if aiohttp is None:
            self._ready = False
            return False
        hc = await self.health_check()
        self._ready = bool(hc.get("ready"))
        return self._ready

    async def ask(self, prompt: str, **kw: Any) -> AsyncGenerator[StreamChunk, None]:
        """Stream response from Ollama /api/chat (or /api/generate when mode='generate')."""
        if aiohttp is None:
            yield StreamChunk(type="error", content="aiohttp is not installed. Run: pip install aiohttp")
            return

        model = kw.get("model", self.config.model)
        use_generate = kw.get("endpoint") == "generate"
        if use_generate:
            url = f"{self._base()}/api/generate"
            payload: Dict[str, Any] = {"model": model, "prompt": prompt, "stream": True}
        else:
            url = f"{self._base()}/api/chat"
            messages: List[Dict[str, str]] = []
            if kw.get("system"):
                messages.append({"role": "system", "content": str(kw["system"])})
            messages.append({"role": "user", "content": prompt})
            payload = {"model": model, "messages": messages, "stream": True}

        timeout = aiohttp.ClientTimeout(total=self.config.timeout)
        for attempt in range(max(1, self.config.max_retries)):
            full_text: List[str] = []
            try:
                async with aiohttp.ClientSession(timeout=timeout) as session:
                    async with session.post(url, json=payload) as resp:
                        if resp.status != 200:
                            err_body = await resp.text()
                            yield StreamChunk(type="error", content=f"Ollama HTTP {resp.status}: {err_body[:300]}")
                            return

                        async for raw_line in resp.content:
                            line = raw_line.decode("utf-8", errors="ignore").strip()
                            if not line:
                                continue
                            try:
                                event = json.loads(line)
                            except json.JSONDecodeError:
                                continue
                            chunk_text = (
                                event.get("response", "")
                                if use_generate
                                else event.get("message", {}).get("content", "")
                            )
                            if chunk_text:
                                full_text.append(str(chunk_text))
                                yield StreamChunk(type="delta", content=str(chunk_text))
                            if event.get("done"):
                                break

                yield StreamChunk(
                    type="final",
                    content="".join(full_text),
                    metadata={"provider": self.name, "model": model, "endpoint": "generate" if use_generate else "chat"},
                )
                return
            except (aiohttp.ClientError, asyncio.TimeoutError) as exc:
                if attempt < self.config.max_retries - 1:
                    await asyncio.sleep(2 ** attempt)
                    continue
                yield StreamChunk(type="error", content=f"Ollama request failed: {exc}")
                return

    async def health_check(self) -> Dict[str, Any]:
        if aiohttp is None:
            return {"provider": self.name, "model": self.config.model, "ready": False, "detail": "missing aiohttp"}
        timeout = aiohttp.ClientTimeout(total=5)
        try:
            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.get(f"{self._base()}/api/tags") as resp:
                    ok = resp.status == 200
                    return {"provider": self.name, "model": self.config.model, "ready": ok, "status": resp.status}
        except Exception as exc:
            return {"provider": self.name, "model": self.config.model, "ready": False, "detail": str(exc)}

    async def list_models(self) -> List[str]:
        if aiohttp is None:
            return list(self.FALLBACK_MODELS)
        timeout = aiohttp.ClientTimeout(total=10)
        try:
            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.get(f"{self._base()}/api/tags") as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        models = [str(m["name"]) for m in data.get("models", []) if isinstance(m, dict) and "name" in m]
                        if models:
                            return models
        except Exception:
            pass
        return list(self.FALLBACK_MODELS)

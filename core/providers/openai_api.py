#!/usr/bin/env python3
"""openai_api.py — OpenAI-compatible API dengan auto model list."""

import os, json, asyncio, aiohttp, re
from typing import AsyncGenerator, Dict, Any, Optional, List

from .base import BaseProvider, ProviderConfig, StreamChunk


class OpenAIProvider(BaseProvider):
    """OpenAI-compatible provider dengan /v1/models fetching."""

    def __init__(self, config: ProviderConfig):
        super().__init__(config)
        self._session: Optional[aiohttp.ClientSession] = None
        self._models: List[str] = []

    async def initialize(self) -> bool:
        if not self.config.api_key:
            self._ready = False
            return False
        try:
            self._session = aiohttp.ClientSession()
            self._ready = True
            await self._fetch_models()
            return True
        except Exception:
            self._ready = False
            return False

    async def _fetch_models(self):
        """Fetch available models dari /v1/models."""
        if not self._session or not self.config.base_url:
            return

        try:
            url = f"{self.config.base_url}/models"
            headers = {"Authorization": f"Bearer {self.config.api_key}"}

            async with self._session.get(url, headers=headers, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    self._models = [m.get("id", "") for m in data.get("data", []) if m.get("id")]
                    # Filter untuk model yang relevan
                    self._models = [m for m in self._models if any(k in m.lower() for k in ["deepseek", "gpt", "claude", "llama", "mistral", "gemini"])]
        except Exception:
            self._models = ["deepseek-chat", "deepseek-coder", "gpt-3.5-turbo", "gpt-4"]

    async def ask(self, prompt: str, **kw) -> AsyncGenerator[StreamChunk, None]:
        if not self._ready:
            yield StreamChunk(type="error", content="NOT_READY")
            return

        messages = kw.get("messages", [{"role": "user", "content": prompt}])
        model = kw.get("model", self.config.model)
        stream = kw.get("stream", True)

        url = f"{self.config.base_url}/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.config.api_key}",
        }
        payload = {
            "model": model,
            "messages": messages,
            "stream": stream,
        }

        try:
            async with self._session.post(url, headers=headers, json=payload, timeout=aiohttp.ClientTimeout(total=self.config.timeout)) as resp:
                if resp.status != 200:
                    err = await resp.text()
                    yield StreamChunk(type="error", content=f"API_{resp.status}: {err[:200]}")
                    return

                full_response = ""

                if stream:
                    async for line in resp.content:
                        line = line.decode('utf-8').strip()
                        if not line or not line.startswith('data:'):
                            continue
                        data_str = line[5:].strip()
                        if data_str == '[DONE]':
                            break
                        try:
                            data = json.loads(data_str)
                            choice = data.get('choices', [{}])[0]
                            delta = choice.get('delta', {})
                            content = delta.get('content', '')
                            if content:
                                full_response += content
                                yield StreamChunk(type="delta", content=content)
                        except Exception:
                            continue
                else:
                    data = await resp.json()
                    full_response = data.get('choices', [{}])[0].get('message', {}).get('content', '')
                    yield StreamChunk(type="content", content=full_response)

                needs_continue = self._check_continue(full_response)
                yield StreamChunk(type="final", content=full_response, metadata={"needs_continue": needs_continue})

        except asyncio.TimeoutError:
            yield StreamChunk(type="error", content="TIMEOUT")
        except Exception as e:
            yield StreamChunk(type="error", content=f"ERROR: {e}")

    def _check_continue(self, response: str) -> bool:
        """Check jika perlu continuation."""
        if not response:
            return False

        if re.search(r"```\w*\s*$", response):
            return True
        if re.search(r"\{\s*$|\[\s*$", response):
            return True

        trunc = ["...(continued)", "[continued]", "to be continued", "sambung", "bersambung"]
        response_lower = response.lower()

        for t in trunc:
            if t in response_lower:
                return True

        last = response[-200:].strip()
        if last and not any(last.endswith(c) for c in [".", "!", "?", ":", "```", ")", "]", "}"]):
            return True

        return False

    async def health_check(self):
        if not self._ready:
            return {"ready": False}
        try:
            url = f"{self.config.base_url}/models"
            headers = {"Authorization": f"Bearer {self.config.api_key}"}
            async with self._session.get(url, headers=headers, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                return {"ready": resp.status == 200, "status": resp.status, "models": len(self._models)}
        except Exception as e:
            return {"ready": False, "error": str(e)}

    async def list_models(self) -> List[str]:
        if not self._models:
            await self._fetch_models()
        return self._models or ["deepseek-chat"]

    async def close(self):
        if self._session:
            await self._session.close()

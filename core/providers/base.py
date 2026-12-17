#!/usr/bin/env python3
"""base.py — Abstract provider base."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import AsyncGenerator, Dict, Any, Optional, List


@dataclass
class ProviderConfig:
    name: str
    model: str = "deepseek-chat"
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    timeout: int = 120
    max_retries: int = 3


@dataclass
class StreamChunk:
    type: str  # think, delta, content, final, error, tool_call
    content: str
    metadata: Optional[Dict] = None


class BaseProvider(ABC):
    def __init__(self, config: ProviderConfig):
        self.config = config
        self._ready = False

    @abstractmethod
    async def initialize(self) -> bool: ...

    @abstractmethod
    async def ask(self, prompt: str, **kw) -> AsyncGenerator[StreamChunk, None]: ...

    @abstractmethod
    async def health_check(self) -> Dict[str, Any]: ...

    @abstractmethod
    async def list_models(self) -> List[str]: ...

    @property
    def is_ready(self): return self._ready

    @property
    def name(self): return self.config.name

    @property
    def model(self): return self.config.model

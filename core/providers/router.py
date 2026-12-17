#!/usr/bin/env python3
"""router.py — Multi-model provider router with fallback."""

from typing import Dict, List, Optional
from .base import BaseProvider


class ProviderRouter:
    """Routes prompts across registered providers with ordered fallback."""

    def __init__(self):
        self._providers: Dict[str, BaseProvider] = {}
        self._priority: List[str] = []

    def register(self, name: str, provider: BaseProvider, priority: Optional[int] = None) -> None:
        self._providers[name] = provider
        if name in self._priority:
            self._priority.remove(name)
        if priority is None:
            self._priority.append(name)
        else:
            self._priority.insert(max(0, priority), name)

    def get(self, name: str) -> Optional[BaseProvider]:
        return self._providers.get(name)

    def select_ready(self, preferred: Optional[str] = None) -> Optional[BaseProvider]:
        if preferred and preferred in self._providers and self._providers[preferred].is_ready:
            return self._providers[preferred]
        for name in self._priority:
            p = self._providers[name]
            if p.is_ready:
                return p
        return None

    def list_registered(self) -> List[str]:
        return list(self._priority)

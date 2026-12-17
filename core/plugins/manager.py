#!/usr/bin/env python3
"""manager.py — Plugin registry & lifecycle manager."""

from typing import Callable, Dict, List, Any


class PluginManager:
    def __init__(self):
        self._plugins: Dict[str, Callable[..., Any]] = {}

    def register(self, name: str, handler: Callable[..., Any]) -> None:
        self._plugins[name] = handler

    def unregister(self, name: str) -> None:
        self._plugins.pop(name, None)

    def invoke(self, name: str, *args: Any, **kwargs: Any) -> Any:
        if name not in self._plugins:
            raise KeyError(f"Plugin not found: {name}")
        return self._plugins[name](*args, **kwargs)

    def list_plugins(self) -> List[str]:
        return sorted(self._plugins.keys())

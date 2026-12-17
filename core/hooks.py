from __future__ import annotations

"""hooks.py — Pre-tool and post-edit hook manager for extensible agent workflows."""

from typing import Any, Callable, Dict, List

HookFn = Callable[[Dict[str, Any]], Any]


class HookManager:
    """Register and trigger lifecycle hooks (`pre_tool`, `post_edit`, `on_error`)."""

    def __init__(self) -> None:
        self._hooks: Dict[str, List[HookFn]] = {}

    def register(self, event: str, handler: HookFn) -> None:
        """Attach a callback handler to a lifecycle event."""
        self._hooks.setdefault(event, []).append(handler)

    def emit(self, event: str, payload: Dict[str, Any]) -> List[Any]:
        """Execute all registered hooks for an event and return their outputs."""
        results: List[Any] = []
        for handler in self._hooks.get(event, []):
            results.append(handler(payload))
        return results

    def events(self) -> List[str]:
        """Return sorted list of events with registered hooks."""
        return sorted(self._hooks.keys())

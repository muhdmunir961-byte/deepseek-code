#!/usr/bin/env python3
"""consciousness.py — Minimal Global Workspace Theory broadcast simulator."""

from typing import Dict, List, Optional


class GlobalWorkspaceSim:
    """Conceptual simulation: highest-salience signal wins workspace broadcast."""

    def __init__(self):
        self._candidates: Dict[str, float] = {}

    def submit(self, signal_id: str, salience: float) -> None:
        self._candidates[signal_id] = float(salience)

    def broadcast(self) -> Optional[str]:
        if not self._candidates:
            return None
        winner = max(self._candidates, key=lambda k: self._candidates[k])
        return winner

    def competing_signals(self) -> List[str]:
        return sorted(self._candidates.keys())

#!/usr/bin/env python3
"""communication.py — Light-time propagation delay and store-and-forward DTN queue."""

from collections import deque
from typing import Deque, Dict, Optional

SPEED_OF_LIGHT_KM_S = 299_792.458


def light_time_delay_seconds(distance_km: float) -> float:
    return round(max(0.0, distance_km) / SPEED_OF_LIGHT_KM_S, 3)


class DTNQueue:
    """Delay-Tolerant Networking bundle store-and-forward queue."""

    def __init__(self):
        self._bundles: Deque[Dict[str, str]] = deque()

    def enqueue(self, source: str, destination: str, payload: str) -> None:
        self._bundles.append({"source": source, "destination": destination, "payload": payload})

    def dequeue(self) -> Optional[Dict[str, str]]:
        return self._bundles.popleft() if self._bundles else None

    def pending_count(self) -> int:
        return len(self._bundles)

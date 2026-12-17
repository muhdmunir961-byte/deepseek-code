#!/usr/bin/env python3
"""websocket.py — Simple in-memory pub/sub hub for WebSocket streaming."""

from typing import Dict, List


class WebSocketHub:
    def __init__(self):
        self._rooms: Dict[str, List[str]] = {}

    def join(self, room: str, client_id: str) -> None:
        self._rooms.setdefault(room, [])
        if client_id not in self._rooms[room]:
            self._rooms[room].append(client_id)

    def leave(self, room: str, client_id: str) -> None:
        if room in self._rooms and client_id in self._rooms[room]:
            self._rooms[room].remove(client_id)

    def broadcast_record(self, room: str, message: str) -> Dict[str, object]:
        return {"room": room, "recipients": list(self._rooms.get(room, [])), "message": message}

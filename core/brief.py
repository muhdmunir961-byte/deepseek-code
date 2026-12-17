#!/usr/bin/env python3
"""brief.py — System-generated brief table (bukan dari AI)."""

import time
from dataclasses import dataclass, field
from typing import List, Optional, Dict
from enum import Enum
from rich.console import Console
from rich.table import Table
from rich.live import Live

from .i18n import t


class BriefStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    DONE = "done"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class BriefItem:
    tool: str
    target: str
    action: str
    status: BriefStatus = BriefStatus.PENDING
    result: str = ""
    duration: float = 0.0
    timestamp: float = field(default_factory=time.time)


class BriefManager:
    """System brief manager — BUKAN dari AI."""

    STATUS = {
        BriefStatus.PENDING: ("yellow", "pending"),
        BriefStatus.RUNNING: ("blue", "running"),
        BriefStatus.DONE: ("green", "done_status"),
        BriefStatus.FAILED: ("red", "failed"),
        BriefStatus.SKIPPED: ("dim", "skipped"),
    }

    def __init__(self):
        self._console = Console()
        self._items: List[BriefItem] = []
        self._live: Optional[Live] = None
        self._start = 0.0

    def start(self):
        self._items = []
        self._start = time.time()

    def add(self, tool: str, target: str, action: str) -> BriefItem:
        item = BriefItem(tool=tool, target=target, action=action)
        self._items.append(item)
        return item

    def update(self, item: BriefItem, status: BriefStatus, result: str = "", duration: float = 0):
        item.status = status
        item.result = result[:50]
        item.duration = duration

    def render(self) -> Table:
        table = Table(
            title=f"[bold]{t('brief_summary')}[/]",
            show_header=True,
            header_style="bold cyan",
            box=None,
            padding=(0, 1),
        )

        table.add_column(t("tool"), style="cyan", width=10)
        table.add_column(t("target"), style="white", width=30)
        table.add_column(t("action"), style="white", width=25)
        table.add_column(t("status"), width=12)

        for item in self._items[-10:]:
            color, label_key = self.STATUS[item.status]
            status_text = t(label_key)
            if item.status == BriefStatus.DONE and item.duration > 0:
                status_text += f" ({item.duration:.1f}s)"

            table.add_row(
                item.tool,
                item.target[:28] + "..." if len(item.target) > 28 else item.target,
                item.action[:23] + "..." if len(item.action) > 23 else item.action,
                f"[{color}]{status_text}[/]",
            )

        return table

    def show(self):
        self._console.print(self.render())

    def start_live(self):
        self._live = Live(self.render(), console=self._console, refresh_per_second=2)
        self._live.start()

    def stop_live(self):
        if self._live:
            self._live.stop()
            self._live = None

    def summary(self) -> Dict:
        return {
            "total": len(self._items),
            "done": sum(1 for i in self._items if i.status == BriefStatus.DONE),
            "failed": sum(1 for i in self._items if i.status == BriefStatus.FAILED),
            "duration": time.time() - self._start,
        }

    def clear(self):
        self._items = []


_brief: Optional[BriefManager] = None

def get_brief() -> BriefManager:
    global _brief
    if _brief is None:
        _brief = BriefManager()
    return _brief

#!/usr/bin/env python3
"""approval.py — Human-in-the-loop command approval."""

import re, threading
from dataclasses import dataclass
from typing import Optional, Set
from enum import Enum
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt

from .i18n import t


class RiskLevel(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class CommandRequest:
    command: str
    reason: str = ""
    risk: RiskLevel = RiskLevel.MEDIUM
    tool: str = "bash"
    target: str = ""
    timeout: int = 60


@dataclass
class ApprovalResult:
    approved: bool
    edited_command: Optional[str] = None
    always_allow: bool = False
    timeout: bool = False


class ApprovalManager:
    """Manages command approvals."""

    RISK_PATTERNS = {
        RiskLevel.CRITICAL: [
            r"rm\s+-rf\s+/(?:\s|$)", r"rm\s+-rf\s+/\*", r":\(\)\s*\{",
            r"dd\s+if=.*of=/dev/", r"mkfs\.", r">\s*/dev/sd[a-z]",
            r"chmod\s+-R\s+777\s+/", r"chown\s+-R",
        ],
        RiskLevel.HIGH: [
            r"rm\s+-rf", r"sudo", r"su\s", r"curl.*\|\s*bash",
            r"wget.*\|\s*bash", r"eval\s", r"exec\s", r"kill\s+-9", r"pkill",
        ],
        RiskLevel.MEDIUM: [
            r"rm\s", r"mv\s", r"cp\s+-r", r"chmod", r"chown", r"kill",
            r"git\s+push", r"git\s+reset", r"npm\s+install", r"pip\s+install", r"pkg\s+install",
        ],
    }

    ALWAYS_ALLOWED = {
        "ls", "pwd", "cd", "cat", "head", "tail", "grep", "find",
        "echo", "printf", "which", "whoami", "date", "df", "du",
        "ps", "top", "free", "uname", "env", "history",
        "git status", "git log", "git diff", "git show",
        "python --version", "node --version", "npm --version",
    }

    def __init__(self):
        self._console = Console()
        self._always_allowed: Set[str] = set()
        self._lock = threading.Lock()

    def assess_risk(self, command: str) -> RiskLevel:
        cmd = command.lower().strip()

        for allowed in self.ALWAYS_ALLOWED:
            if cmd.startswith(allowed.lower()):
                return RiskLevel.LOW

        for pattern in self.RISK_PATTERNS[RiskLevel.CRITICAL]:
            if re.search(pattern, cmd):
                return RiskLevel.CRITICAL

        for pattern in self.RISK_PATTERNS[RiskLevel.HIGH]:
            if re.search(pattern, cmd):
                return RiskLevel.HIGH

        for pattern in self.RISK_PATTERNS[RiskLevel.MEDIUM]:
            if re.search(pattern, cmd):
                return RiskLevel.MEDIUM

        return RiskLevel.LOW

    def request_approval(self, req: CommandRequest) -> ApprovalResult:
        with self._lock:
            if req.command in self._always_allowed:
                return ApprovalResult(approved=True)

        if req.risk == RiskLevel.LOW:
            return ApprovalResult(approved=True)

        return self._show_ui(req)

    def _show_ui(self, req: CommandRequest) -> ApprovalResult:
        colors = {
            RiskLevel.LOW: "green",
            RiskLevel.MEDIUM: "yellow",
            RiskLevel.HIGH: "orange",
            RiskLevel.CRITICAL: "red bold",
        }

        table = Table(show_header=False, box=None, padding=(0, 2))
        table.add_column(style="cyan", width=12)
        table.add_column(style="white")

        table.add_row(t("command"), f"[bold]{req.command}[/]")
        if req.reason:
            table.add_row(t("reason"), req.reason)
        table.add_row(t("risk"), f"[{colors[req.risk]}]{req.risk.value.upper()}[/]")

        self._console.print(Panel(table, border_style=colors[req.risk].split()[0], padding=(1, 2)))

        self._console.print(
            f"  [green][Y][/] {t('approve')}  "
            f"[red][N][/] {t('reject')}  "
            f"[yellow][E][/] {t('edit')}  "
            f"[blue][A][/] {t('always')}"
        )

        result = ApprovalResult(approved=False)

        try:
            user_input = self._timed_input("> ", req.timeout)

            if user_input is None:
                self._console.print(f"[red]⏱️ Timeout[/]")
                result.timeout = True
                return result

            user_input = user_input.strip().upper()

            if user_input in ("Y", "YES"):
                result.approved = True
            elif user_input in ("N", "NO", ""):
                result.approved = False
            elif user_input in ("E", "EDIT"):
                new_cmd = Prompt.ask("Edit command", default=req.command)
                result.approved = True
                result.edited_command = new_cmd
            elif user_input in ("A", "ALWAYS"):
                result.approved = True
                result.always_allow = True
                with self._lock:
                    self._always_allowed.add(req.command)
            else:
                result.approved = False

        except (EOFError, KeyboardInterrupt):
            result.approved = False

        status = t("approved") if result.approved else t("rejected")
        color = "green" if result.approved else "red"
        self._console.print(f"[{color}]{status}[/]\n")

        return result

    def _timed_input(self, prompt: str, timeout: int) -> Optional[str]:
        result = [None]

        def _input():
            try:
                result[0] = input(prompt)
            except Exception:
                result[0] = None

        thread = threading.Thread(target=_input, daemon=True)
        thread.start()
        thread.join(timeout)
        return result[0]

    def clear_session(self):
        with self._lock:
            self._always_allowed.clear()


_approval: Optional[ApprovalManager] = None

def get_approval() -> ApprovalManager:
    global _approval
    if _approval is None:
        _approval = ApprovalManager()
    return _approval

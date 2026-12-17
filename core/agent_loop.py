from __future__ import annotations

"""agent_loop.py — Autonomous multi-step tool-calling loop with JSON tool dispatch and approval gate."""

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from core.tools.diff_edit import DiffEditor

_TOOL_BLOCK_RE = re.compile(r"<tool_call>\s*(\{.*?\})\s*</tool_call>", re.DOTALL)


@dataclass
class ToolCall:
    """Structured tool invocation parsed from model output."""

    name: str
    arguments: Dict[str, Any] = field(default_factory=dict)


@dataclass
class LoopTraceStep:
    """Single iteration record emitted by AgentLoop."""

    step: int
    raw_output: str
    tool_call: Optional[ToolCall] = None
    tool_result: Optional[str] = None
    approved: bool = True


@dataclass
class LoopResult:
    """Final outcome of an autonomous agent loop execution."""

    final_answer: str
    steps: List[LoopTraceStep] = field(default_factory=list)
    completed: bool = True


def parse_tool_call(text: str) -> Optional[ToolCall]:
    """Extract the first `<tool_call>{...}</tool_call>` JSON block from model text."""
    match = _TOOL_BLOCK_RE.search(text)
    if not match:
        return None
    try:
        payload = json.loads(match.group(1))
    except json.JSONDecodeError:
        return None
    if not isinstance(payload, dict) or "name" not in payload:
        return None
    args = payload.get("arguments", {})
    return ToolCall(name=str(payload["name"]), arguments=args if isinstance(args, dict) else {})


class AgentLoop:
    """Runs an iterative plan -> tool_call -> approval -> observation -> final_answer loop."""

    def __init__(
        self,
        llm_fn: Callable[[List[Dict[str, str]]], str],
        workspace: Optional[Path] = None,
        approval_fn: Optional[Callable[[ToolCall], bool]] = None,
        max_steps: int = 12,
    ) -> None:
        self.llm_fn = llm_fn
        self.workspace = Path(workspace).resolve() if workspace else Path.cwd().resolve()
        self.approval_fn = approval_fn or (lambda _call: True)
        self.max_steps = max(1, int(max_steps))
        self.editor = DiffEditor()
        self._tools: Dict[str, Callable[[Dict[str, Any]], str]] = {}
        self._register_default_tools()

    def register_tool(self, name: str, handler: Callable[[Dict[str, Any]], str]) -> None:
        """Register or override a callable tool handler."""
        self._tools[name] = handler

    def available_tools(self) -> List[str]:
        """Return sorted list of registered tool names."""
        return sorted(self._tools.keys())

    def _resolve(self, raw_path: str) -> Path:
        p = Path(raw_path).expanduser()
        return p if p.is_absolute() else (self.workspace / p).resolve()

    def _register_default_tools(self) -> None:
        def _read(args: Dict[str, Any]) -> str:
            path = self._resolve(str(args.get("path", "")))
            if not path.is_file():
                return f"Error: file not found: {path}"
            return path.read_text(encoding="utf-8", errors="replace")[:16000]

        def _write(args: Dict[str, Any]) -> str:
            path = self._resolve(str(args.get("path", "")))
            res = self.editor.apply_write(path, str(args.get("content", "")))
            return f"{res.message}\n{res.diff[:4000]}"

        def _edit(args: Dict[str, Any]) -> str:
            path = self._resolve(str(args.get("path", "")))
            res = self.editor.apply_replace(
                path,
                old=str(args.get("old", "")),
                new=str(args.get("new", "")),
                replace_all=bool(args.get("replace_all", False)),
            )
            return f"{res.message}\n{res.diff[:4000]}"

        def _undo(_args: Dict[str, Any]) -> str:
            return str(self.editor.undo()["message"])

        def _glob(args: Dict[str, Any]) -> str:
            pattern = str(args.get("pattern", "*"))
            matches = sorted(str(p.relative_to(self.workspace)) for p in self.workspace.glob(pattern))
            return "\n".join(matches[:200]) or "(no matches)"

        def _grep(args: Dict[str, Any]) -> str:
            needle = str(args.get("pattern", ""))
            hits: List[str] = []
            for p in sorted(self.workspace.rglob("*")):
                if not p.is_file() or p.stat().st_size > 1_000_000:
                    continue
                try:
                    for idx, line in enumerate(p.read_text(encoding="utf-8", errors="ignore").splitlines(), start=1):
                        if needle in line:
                            hits.append(f"{p.relative_to(self.workspace)}:{idx}: {line.strip()}")
                            if len(hits) >= 100:
                                return "\n".join(hits)
                except OSError:
                    continue
            return "\n".join(hits) or "(no matches)"

        self.register_tool("read", _read)
        self.register_tool("write", _write)
        self.register_tool("edit", _edit)
        self.register_tool("undo", _undo)
        self.register_tool("glob", _glob)
        self.register_tool("grep", _grep)

    def run(self, user_prompt: str, system_prompt: str = "") -> LoopResult:
        """Execute the autonomous loop until no tool_call is returned or max_steps is hit."""
        messages: List[Dict[str, str]] = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": user_prompt})
        trace: List[LoopTraceStep] = []

        for step_idx in range(1, self.max_steps + 1):
            raw = self.llm_fn(messages)
            call = parse_tool_call(raw)
            if call is None:
                trace.append(LoopTraceStep(step=step_idx, raw_output=raw))
                return LoopResult(final_answer=raw, steps=trace, completed=True)

            if not self.approval_fn(call):
                obs = f"REJECTED: tool '{call.name}' was denied by user approval policy."
                trace.append(LoopTraceStep(step=step_idx, raw_output=raw, tool_call=call, tool_result=obs, approved=False))
                messages.append({"role": "assistant", "content": raw})
                messages.append({"role": "user", "content": f"<tool_result name='{call.name}'>{obs}</tool_result>"})
                continue

            handler = self._tools.get(call.name)
            if handler is None:
                obs = f"Error: unknown tool '{call.name}'. Available: {', '.join(self.available_tools())}"
            else:
                try:
                    obs = str(handler(call.arguments))
                except Exception as exc:
                    obs = f"Error executing '{call.name}': {exc}"

            trace.append(LoopTraceStep(step=step_idx, raw_output=raw, tool_call=call, tool_result=obs, approved=True))
            messages.append({"role": "assistant", "content": raw})
            messages.append({"role": "user", "content": f"<tool_result name='{call.name}'>{obs}</tool_result>"})

        return LoopResult(
            final_answer=f"Stopped after reaching max_steps={self.max_steps}.",
            steps=trace,
            completed=False,
        )

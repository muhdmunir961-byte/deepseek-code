from __future__ import annotations

"""autonomy_engine.py — Unified autonomous coding engine tying rules, repo map, tests, git, and AgentLoop."""

from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from core.agent_loop import AgentLoop, LoopResult, ToolCall
from core.intelligence.repo_map import build_repo_map
from core.project_rules import load_project_rules
from core.tools.git_checkpoint import create_checkpoint, diff_stat
from core.tools.test_runner import run_unittest_suite


class AutonomyEngine:
    """High-level DeepSeek Code autonomous engine ready for interactive CLI or headless runs."""

    def __init__(
        self,
        llm_fn: Callable[[List[Dict[str, str]]], str],
        workspace: Optional[Path] = None,
        approval_fn: Optional[Callable[[ToolCall], bool]] = None,
        max_steps: int = 15,
    ) -> None:
        self.workspace = (Path(workspace) if workspace else Path.cwd()).resolve()
        self.loop = AgentLoop(
            llm_fn=llm_fn,
            workspace=self.workspace,
            approval_fn=approval_fn,
            max_steps=max_steps,
        )
        self._register_extended_tools()

    def _register_extended_tools(self) -> None:
        def _run_tests(args: Dict[str, Any]) -> str:
            tdir = str(args.get("test_dir", "tests"))
            res = run_unittest_suite(cwd=self.workspace, test_dir=tdir)
            status = "PASS" if res.passed else "FAIL"
            fails = ", ".join(res.failures) if res.failures else "none"
            return f"[{status}] ran={res.ran_count} failures={fails}\n{res.output[:4000]}"

        def _repo_map(_args: Dict[str, Any]) -> str:
            return build_repo_map(self.workspace)

        def _checkpoint(args: Dict[str, Any]) -> str:
            label = str(args.get("label", "deepseek-checkpoint"))
            out = create_checkpoint(label=label, cwd=self.workspace)
            return str(out.get("message", out))

        def _diff(_args: Dict[str, Any]) -> str:
            return diff_stat(cwd=self.workspace) or "(no unstaged changes)"

        self.loop.register_tool("run_tests", _run_tests)
        self.loop.register_tool("repo_map", _repo_map)
        self.loop.register_tool("checkpoint", _checkpoint)
        self.loop.register_tool("diff_stat", _diff)

    def build_system_prompt(self) -> str:
        """Assemble system prompt from project rules, repo map, and tool protocol."""
        tools_list = ", ".join(self.loop.available_tools())
        parts: List[str] = [
            "You are DeepSeek Code, an autonomous software engineering agent.",
            f"Available tools: {tools_list}.",
            'To invoke a tool, emit: <tool_call>{"name": "<tool>", "arguments": {...}}</tool_call>.',
            "Always run `run_tests` after modifying code and fix any failures before giving your final answer.",
        ]
        rules = load_project_rules(self.workspace)
        if rules:
            parts.append(rules)
        rmap = build_repo_map(self.workspace, max_files=60, max_chars=4000)
        if rmap:
            parts.append(f"### Repository Map\n{rmap}")
        return "\n\n".join(parts)

    def run_task(self, task: str) -> LoopResult:
        """Execute a coding task with full project context and autonomous tool loop."""
        return self.loop.run(task, system_prompt=self.build_system_prompt())

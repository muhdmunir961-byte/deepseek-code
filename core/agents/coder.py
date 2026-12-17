#!/usr/bin/env python3
"""coder.py — CoderAgent specialized agent."""

from .base import BaseAgent, AgentTask, AgentResult


class CoderAgent(BaseAgent):
    def __init__(self, name: str = "coder"):
        super().__init__(name=name, role="coder")

    def run(self, task: AgentTask) -> AgentResult:
        return AgentResult(
            task_id=task.task_id,
            agent=self.name,
            success=True,
            output=f"[{self.role.upper()}] Drafts modular PEP 8 implementation: {task.instruction}",
            metadata={"role": self.role},
        )

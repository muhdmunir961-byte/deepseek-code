#!/usr/bin/env python3
"""documenter.py — DocumenterAgent specialized agent."""

from .base import BaseAgent, AgentTask, AgentResult


class DocumenterAgent(BaseAgent):
    def __init__(self, name: str = "documenter"):
        super().__init__(name=name, role="documenter")

    def run(self, task: AgentTask) -> AgentResult:
        return AgentResult(
            task_id=task.task_id,
            agent=self.name,
            success=True,
            output=f"[{self.role.upper()}] Produces docstrings, API docs, and README updates: {task.instruction}",
            metadata={"role": self.role},
        )

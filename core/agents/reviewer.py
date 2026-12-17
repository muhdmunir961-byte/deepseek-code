#!/usr/bin/env python3
"""reviewer.py — ReviewerAgent specialized agent."""

from .base import BaseAgent, AgentTask, AgentResult


class ReviewerAgent(BaseAgent):
    def __init__(self, name: str = "reviewer"):
        super().__init__(name=name, role="reviewer")

    def run(self, task: AgentTask) -> AgentResult:
        return AgentResult(
            task_id=task.task_id,
            agent=self.name,
            success=True,
            output=f"[{self.role.upper()}] Reviews correctness, readability, and security: {task.instruction}",
            metadata={"role": self.role},
        )

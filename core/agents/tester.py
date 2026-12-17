#!/usr/bin/env python3
"""tester.py — TesterAgent specialized agent."""

from .base import BaseAgent, AgentTask, AgentResult


class TesterAgent(BaseAgent):
    def __init__(self, name: str = "tester"):
        super().__init__(name=name, role="tester")

    def run(self, task: AgentTask) -> AgentResult:
        return AgentResult(
            task_id=task.task_id,
            agent=self.name,
            success=True,
            output=f"[{self.role.upper()}] Designs unit and edge-case test plans: {task.instruction}",
            metadata={"role": self.role},
        )

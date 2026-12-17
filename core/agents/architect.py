#!/usr/bin/env python3
"""architect.py — ArchitectAgent specialized agent."""

from .base import BaseAgent, AgentTask, AgentResult


class ArchitectAgent(BaseAgent):
    def __init__(self, name: str = "architect"):
        super().__init__(name=name, role="architect")

    def run(self, task: AgentTask) -> AgentResult:
        return AgentResult(
            task_id=task.task_id,
            agent=self.name,
            success=True,
            output=f"[{self.role.upper()}] Defines system boundaries and interfaces: {task.instruction}",
            metadata={"role": self.role},
        )

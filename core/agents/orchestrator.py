#!/usr/bin/env python3
"""orchestrator.py — Sequential/pipeline multi-agent orchestrator."""

from typing import Dict, List
from .base import BaseAgent, AgentTask, AgentResult
from .coder import CoderAgent
from .reviewer import ReviewerAgent
from .tester import TesterAgent
from .documenter import DocumenterAgent
from .architect import ArchitectAgent


class AgentOrchestrator:
    """Registers specialized agents and executes task pipelines."""

    def __init__(self, register_defaults: bool = True):
        self._agents: Dict[str, BaseAgent] = {}
        if register_defaults:
            for agent in (ArchitectAgent(), CoderAgent(), ReviewerAgent(), TesterAgent(), DocumenterAgent()):
                self.register(agent)

    def register(self, agent: BaseAgent) -> None:
        self._agents[agent.role] = agent

    def roles(self) -> List[str]:
        return sorted(self._agents.keys())

    def dispatch(self, task: AgentTask) -> AgentResult:
        agent = self._agents.get(task.role)
        if not agent:
            return AgentResult(task_id=task.task_id, agent="orchestrator", success=False, output=f"Unknown role: {task.role}")
        return agent.run(task)

    def run_pipeline(self, tasks: List[AgentTask]) -> List[AgentResult]:
        return [self.dispatch(t) for t in tasks]

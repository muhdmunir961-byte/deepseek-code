"""v20 Multi-Agent System."""
from .base import BaseAgent, AgentTask, AgentResult
from .orchestrator import AgentOrchestrator
from .coder import CoderAgent
from .reviewer import ReviewerAgent
from .tester import TesterAgent
from .documenter import DocumenterAgent
from .architect import ArchitectAgent

__all__ = [
    "BaseAgent", "AgentTask", "AgentResult", "AgentOrchestrator",
    "CoderAgent", "ReviewerAgent", "TesterAgent", "DocumenterAgent", "ArchitectAgent",
]

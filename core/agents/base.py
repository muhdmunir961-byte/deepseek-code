#!/usr/bin/env python3
"""base.py — Abstract agent contract."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, Any


@dataclass
class AgentTask:
    task_id: str
    role: str
    instruction: str
    context: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AgentResult:
    task_id: str
    agent: str
    success: bool
    output: str
    metadata: Dict[str, Any] = field(default_factory=dict)


class BaseAgent(ABC):
    def __init__(self, name: str, role: str):
        self.name = name
        self.role = role

    @abstractmethod
    def run(self, task: AgentTask) -> AgentResult: ...

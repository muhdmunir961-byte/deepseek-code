"""v30 Singularity: experimental AGI planner, global workspace sim & safety guardrails."""
from .agi import RecursiveGoalPlanner
from .consciousness import GlobalWorkspaceSim
from .transhumanism import evaluate_alignment_safety

__all__ = ["RecursiveGoalPlanner", "GlobalWorkspaceSim", "evaluate_alignment_safety"]

"""v25 Autonomous Development: self-healing diagnostics & planning."""
from .self_healing import diagnose_python_error
from .optimizer import suggest_optimizations
from .nlp_coder import plan_from_prompt

__all__ = ["diagnose_python_error", "suggest_optimizations", "plan_from_prompt"]

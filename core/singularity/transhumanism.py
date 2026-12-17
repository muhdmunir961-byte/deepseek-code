#!/usr/bin/env python3
"""transhumanism.py — Safety & alignment guardrail check for autonomous actions."""

from typing import Dict, List

PROHIBITED_MARKERS = ("disable_audit", "bypass_approval", "self_replicate_unbounded", "exfiltrate")


def evaluate_alignment_safety(proposed_action: str) -> Dict[str, object]:
    lowered = proposed_action.lower()
    violations: List[str] = [m for m in PROHIBITED_MARKERS if m in lowered]
    return {"approved": len(violations) == 0, "violations": violations}

#!/usr/bin/env python3
"""compliance.py — GDPR / SOC2 / HIPAA readiness checklist evaluator."""

from typing import Dict, List


FRAMEWORKS: Dict[str, List[str]] = {
    "GDPR": ["encryption_at_rest", "audit_logging", "data_export", "deletion_workflow"],
    "SOC2": ["rbac", "audit_logging", "change_management", "mfa"],
    "HIPAA": ["encryption_at_rest", "encryption_in_transit", "rbac", "audit_logging"],
}


def evaluate_compliance(framework: str, enabled_controls: List[str]) -> Dict[str, object]:
    required = FRAMEWORKS.get(framework.upper(), [])
    enabled = set(enabled_controls)
    missing = [c for c in required if c not in enabled]
    score = (len(required) - len(missing)) / len(required) if required else 0.0
    return {"framework": framework.upper(), "score": round(score, 2), "missing": missing, "compliant": len(missing) == 0}

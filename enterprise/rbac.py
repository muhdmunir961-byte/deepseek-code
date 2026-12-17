#!/usr/bin/env python3
"""rbac.py — Role-Based Access Control (RBAC) policy checker."""

from __future__ import annotations

from typing import Dict, Set

DEFAULT_ROLES: Dict[str, Set[str]] = {
    "viewer": {"read"},
    "developer": {"read", "write", "run_tests"},
    "admin": {"read", "write", "run_tests", "deploy", "manage_users", "audit"},
}


class RBACManager:
    def __init__(self, roles: Dict[str, Set[str]] | None = None):
        self.roles = {k: set(v) for k, v in (roles or DEFAULT_ROLES).items()}

    def is_allowed(self, role: str, permission: str) -> bool:
        return permission in self.roles.get(role, set())

#!/usr/bin/env python3
"""security.py — Lightweight Python SAST scanner."""

import re
from typing import List, Dict

RULES = [
    ("HIGH", "eval_usage", r"\beval\s*\(", "Avoid eval(); use ast.literal_eval or explicit parsing."),
    ("HIGH", "exec_usage", r"\bexec\s*\(", "Avoid exec(); execute only vetted code paths."),
    ("MEDIUM", "shell_true", r"subprocess\.[A-Za-z_]+\([^)]*shell\s*=\s*True", "Avoid shell=True with untrusted input."),
    ("MEDIUM", "hardcoded_secret", r"(?i)(api_key|secret|password|token)\s*=\s*['\"][^'\"]{8,}['\"]", "Possible hardcoded secret detected."),
    ("LOW", "pickle_load", r"\bpickle\.loads?\s*\(", "Unpickling untrusted data allows code execution."),
]


def scan_security_issues(source: str) -> List[Dict[str, object]]:
    findings: List[Dict[str, object]] = []
    for idx, line in enumerate(source.splitlines(), start=1):
        for severity, rule, pattern, message in RULES:
            if re.search(pattern, line):
                findings.append({"line": idx, "severity": severity, "rule": rule, "message": message})
    return findings

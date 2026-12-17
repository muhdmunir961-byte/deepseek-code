#!/usr/bin/env python3
"""kubernetes.py — kubectl availability and pod status wrapper."""

import shutil
from .shell import run_command


def kubectl_available() -> bool:
    return shutil.which("kubectl") is not None


def get_pods(namespace: str = "default") -> str:
    if not kubectl_available():
        return "kubectl CLI not installed"
    return run_command(f"kubectl get pods -n {namespace}", timeout=15)["stdout"].strip()

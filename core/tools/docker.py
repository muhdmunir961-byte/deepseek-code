#!/usr/bin/env python3
"""docker.py — Docker CLI inspection wrapper."""

import shutil
from .shell import run_command


def docker_available() -> bool:
    return shutil.which("docker") is not None


def docker_ps() -> str:
    if not docker_available():
        return "docker CLI not installed"
    return run_command("docker ps --format '{{.Names}}: {{.Status}}'", timeout=10)["stdout"].strip()

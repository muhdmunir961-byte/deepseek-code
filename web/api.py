#!/usr/bin/env python3
"""api.py — Framework-agnostic REST API route definitions (works with FastAPI or stdlib)."""

from typing import Callable, Dict, Any
from core.version import get_version, list_versions
from core.platform import detect_platform


def create_api_routes() -> Dict[str, Callable[[], Dict[str, Any]]]:
    return {
        "GET /health": lambda: {"status": "ok", "version": get_version()},
        "GET /platform": lambda: detect_platform().to_dict(),
        "GET /versions": lambda: {"versions": [v.major for v in list_versions()]},
    }

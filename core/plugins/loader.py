#!/usr/bin/env python3
"""loader.py — Dynamic Python plugin loader."""

from __future__ import annotations

import importlib.util
from pathlib import Path
from types import ModuleType


def load_plugin_module(path: Path, name: str | None = None) -> ModuleType:
    mod_name = name or f"agentdeep_plugin_{path.stem}"
    spec = importlib.util.spec_from_file_location(mod_name, str(path))
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load plugin from {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

#!/usr/bin/env python3
"""media.py — Declarative media generation job specification."""

from typing import Dict


def media_job_spec(kind: str, prompt: str, provider: str = "adapter-default") -> Dict[str, str]:
    return {"kind": kind, "prompt": prompt, "provider": provider, "status": "queued"}

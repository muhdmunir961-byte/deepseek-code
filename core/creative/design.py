#!/usr/bin/env python3
"""design.py — Extract CSS custom properties (design tokens)."""

import re
from typing import Dict


def extract_css_variables(css_text: str) -> Dict[str, str]:
    return {k.strip(): v.strip() for k, v in re.findall(r"(--[A-Za-z0-9_-]+)\s*:\s*([^;]+);", css_text)}

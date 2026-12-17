#!/usr/bin/env python3
"""auto_continue.py — Handle DeepSeek auto-continuation."""

import re
from typing import Optional
from dataclasses import dataclass


@dataclass
class ContinueState:
    """State untuk continuation."""
    original_prompt: str
    partial_response: str
    continue_count: int = 0
    max_continues: int = 5


class AutoContinue:
    """Handle auto-continuation bila DeepSeek stop."""

    INCOMPLETE_PATTERNS = [
        r"```\w*\s*$",
        r"<<<TOOL>>>\s*$",
        r"\{\s*$",
        r"\[\s*$",
        r"\(\s*$",
        r"=\s*$",
        r"->\s*$",
        r":\s*$",
        r",\s*$",
    ]

    CONTINUE_PHRASES = [
        "sambung", "bersambung", "continue", "continued",
        "to be continued", "lanjut", "selanjutnya",
        "...(continued)", "[continued]", "[to be continued]",
    ]

    def __init__(self):
        self._states: dict = {}

    def check_needs_continue(self, response: str) -> bool:
        """Check jika response perlu continuation."""
        if not response or len(response) < 100:
            return False

        for pattern in self.INCOMPLETE_PATTERNS:
            if re.search(pattern, response):
                return True

        response_lower = response.lower()
        for phrase in self.CONTINUE_PHRASES:
            if phrase in response_lower:
                return True

        last_100 = response[-100:].strip()
        if last_100:
            last_word = last_100.split()[-1] if last_100.split() else ""
            if last_word and not any(last_word.endswith(c) for c in [".", "!", "?", ":", ";", ")", "]", "}", "```"]):
                last_line = response.splitlines()[-1].strip() if response.splitlines() else ""
                if last_line and len(last_line) > 10:
                    return True

        return False

    def build_continue_prompt(self, state: ContinueState) -> str:
        """Build prompt untuk continuation."""
        lines = state.partial_response.splitlines()

        last_complete_idx = 0
        for i, line in enumerate(lines):
            if line.strip() and any(line.strip().endswith(c) for c in [".", "!", "?", ":", "```", ")", "]", "}"]):
                last_complete_idx = i

        incomplete = "\n".join(lines[last_complete_idx + 1:]) if last_complete_idx < len(lines) - 1 else ""

        if not incomplete:
            incomplete = state.partial_response[-500:]

        prompt = f"""Lanjutkan dari sini. Jangan ulang apa yang sudah ditulis.

{incomplete}

Sambung dari tempat terakhir. Tulis sahaja continuation, tidak perlu intro."""

        return prompt

    def clean_response(self, response: str) -> str:
        """Clean response — remove continuation artifacts."""
        cleaned = response
        for phrase in self.CONTINUE_PHRASES:
            cleaned = cleaned.replace(phrase, "")

        if cleaned.count("```") % 2 == 1:
            cleaned += "\n```"

        open_braces = cleaned.count("{") - cleaned.count("}")
        open_brackets = cleaned.count("[") - cleaned.count("]")
        open_parens = cleaned.count("(") - cleaned.count(")")

        if open_braces > 0:
            cleaned += "}" * open_braces
        if open_brackets > 0:
            cleaned += "]" * open_brackets
        if open_parens > 0:
            cleaned += ")" * open_parens

        return cleaned.strip()

    def start_state(self, prompt: str) -> ContinueState:
        """Start new continuation state."""
        state = ContinueState(original_prompt=prompt, partial_response="")
        self._states[id(state)] = state
        return state

    def update_state(self, state: ContinueState, response: str):
        """Update state dengan new response."""
        state.partial_response += response
        state.continue_count += 1


_auto_continue: Optional[AutoContinue] = None

def get_auto_continue() -> AutoContinue:
    global _auto_continue
    if _auto_continue is None:
        _auto_continue = AutoContinue()
    return _auto_continue

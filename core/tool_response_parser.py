from __future__ import annotations

"""tool_response_parser.py — Parse native tool calls from OpenAI, Anthropic, and Gemini responses."""

import json
from typing import Any, Dict, List

from core.agent_loop import ToolCall, parse_tool_call


def parse_openai_tool_calls(response: Dict[str, Any]) -> List[ToolCall]:
    """Extract ToolCall objects from an OpenAI Chat Completions JSON response."""
    calls: List[ToolCall] = []
    choices = response.get("choices", [])
    if not isinstance(choices, list) or not choices:
        return calls
    msg = choices[0].get("message", {}) if isinstance(choices[0], dict) else {}
    raw_calls = msg.get("tool_calls", [])
    if not isinstance(raw_calls, list):
        return calls
    for item in raw_calls:
        if not isinstance(item, dict):
            continue
        fn = item.get("function", {})
        if not isinstance(fn, dict) or "name" not in fn:
            continue
        raw_args = fn.get("arguments", {})
        if isinstance(raw_args, str):
            try:
                args = json.loads(raw_args) if raw_args.strip() else {}
            except json.JSONDecodeError:
                args = {}
        elif isinstance(raw_args, dict):
            args = raw_args
        else:
            args = {}
        calls.append(ToolCall(name=str(fn["name"]), arguments=args if isinstance(args, dict) else {}))
    return calls


def parse_anthropic_tool_calls(response: Dict[str, Any]) -> List[ToolCall]:
    """Extract ToolCall objects from an Anthropic Messages JSON response."""
    calls: List[ToolCall] = []
    blocks = response.get("content", [])
    if not isinstance(blocks, list):
        return calls
    for block in blocks:
        if not isinstance(block, dict) or block.get("type") != "tool_use":
            continue
        name = block.get("name")
        if not name:
            continue
        inp = block.get("input", {})
        calls.append(ToolCall(name=str(name), arguments=inp if isinstance(inp, dict) else {}))
    return calls


def parse_gemini_tool_calls(response: Dict[str, Any]) -> List[ToolCall]:
    """Extract ToolCall objects from a Google Gemini generateContent JSON response."""
    calls: List[ToolCall] = []
    candidates = response.get("candidates", [])
    if not isinstance(candidates, list) or not candidates:
        return calls
    parts = candidates[0].get("content", {}).get("parts", []) if isinstance(candidates[0], dict) else []
    if not isinstance(parts, list):
        return calls
    for part in parts:
        if not isinstance(part, dict) or "functionCall" not in part:
            continue
        fc = part["functionCall"]
        if isinstance(fc, dict) and fc.get("name"):
            args = fc.get("args", {})
            calls.append(ToolCall(name=str(fc["name"]), arguments=args if isinstance(args, dict) else {}))
    return calls


def parse_any_tool_calls(payload: Any) -> List[ToolCall]:
    """Auto-detect OpenAI, Anthropic, Gemini JSON dicts or `<tool_call>` text blocks."""
    if isinstance(payload, str):
        one = parse_tool_call(payload)
        return [one] if one is not None else []
    if not isinstance(payload, dict):
        return []
    for parser in (parse_openai_tool_calls, parse_anthropic_tool_calls, parse_gemini_tool_calls):
        found = parser(payload)
        if found:
            return found
    return []

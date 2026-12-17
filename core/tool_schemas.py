from __future__ import annotations

"""tool_schemas.py — Native tool/function-calling schemas for OpenAI, Anthropic, and Gemini."""

from typing import Any, Dict, List

TOOL_SPECS: List[Dict[str, Any]] = [
    {
        "name": "read",
        "description": "Read text contents of a file inside the workspace.",
        "parameters": {
            "type": "object",
            "properties": {"path": {"type": "string", "description": "Relative or absolute file path."}},
            "required": ["path"],
        },
    },
    {
        "name": "write",
        "description": "Write full contents to a file with unified diff preview and undo snapshot.",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string"},
                "content": {"type": "string"},
            },
            "required": ["path", "content"],
        },
    },
    {
        "name": "edit",
        "description": "Replace a target snippet inside an existing file with unified diff preview and undo snapshot.",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string"},
                "old": {"type": "string"},
                "new": {"type": "string"},
                "replace_all": {"type": "boolean"},
            },
            "required": ["path", "old", "new"],
        },
    },
    {
        "name": "undo",
        "description": "Revert the most recent file edit performed in this session.",
        "parameters": {"type": "object", "properties": {}},
    },
    {
        "name": "glob",
        "description": "Find files matching a glob pattern inside the workspace.",
        "parameters": {
            "type": "object",
            "properties": {"pattern": {"type": "string"}},
            "required": ["pattern"],
        },
    },
    {
        "name": "grep",
        "description": "Search for a text pattern across workspace files.",
        "parameters": {
            "type": "object",
            "properties": {"pattern": {"type": "string"}},
            "required": ["pattern"],
        },
    },
    {
        "name": "run_tests",
        "description": "Run the project unittest suite and return pass/fail diagnostics.",
        "parameters": {
            "type": "object",
            "properties": {"test_dir": {"type": "string"}},
        },
    },
    {
        "name": "repo_map",
        "description": "Return a compact AST outline of files, classes, and functions in the repository.",
        "parameters": {"type": "object", "properties": {}},
    },
    {
        "name": "checkpoint",
        "description": "Create a non-destructive git stash checkpoint of current workspace changes.",
        "parameters": {
            "type": "object",
            "properties": {"label": {"type": "string"}},
        },
    },
]


def to_openai_tools() -> List[Dict[str, Any]]:
    """Format tool specs for OpenAI-compatible Chat Completions API."""
    return [
        {
            "type": "function",
            "function": {
                "name": s["name"],
                "description": s["description"],
                "parameters": s["parameters"],
            },
        }
        for s in TOOL_SPECS
    ]


def to_anthropic_tools() -> List[Dict[str, Any]]:
    """Format tool specs for Anthropic Messages API."""
    return [
        {
            "name": s["name"],
            "description": s["description"],
            "input_schema": s["parameters"],
        }
        for s in TOOL_SPECS
    ]


def to_gemini_tools() -> List[Dict[str, Any]]:
    """Format tool specs for Google Gemini generateContent API."""
    return [
        {
            "functionDeclarations": [
                {
                    "name": s["name"],
                    "description": s["description"],
                    "parameters": s["parameters"],
                }
                for s in TOOL_SPECS
            ]
        }
    ]

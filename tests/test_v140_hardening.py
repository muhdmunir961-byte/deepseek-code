from __future__ import annotations

"""test_v140_hardening.py — Tests for native tool response parsers, LSP JSON-RPC, hooks, and SKILL.md loader."""

import asyncio
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import cli
from core.hooks import HookManager
from core.intelligence.lsp_jsonrpc import LSPJsonRpcClient, encode_lsp_message
from core.skills_loader import load_skills
from core.tool_response_parser import (
    parse_anthropic_tool_calls,
    parse_any_tool_calls,
    parse_gemini_tool_calls,
    parse_openai_tool_calls,
)


class TestV140Hardening(unittest.TestCase):
    def test_default_cli_shows_current_release_not_generation_history(self) -> None:
        output = io.StringIO()
        with patch("sys.argv", ["cli.py"]), contextlib.redirect_stdout(output):
            self.assertEqual(cli.main(), 0)
        self.assertIn("AgentDeep v1.4.0", output.getvalue())
        self.assertNotIn("v18 [Foundation]", output.getvalue())

    def test_native_tool_response_parsers(self) -> None:
        oai = {
            "choices": [{
                "message": {
                    "tool_calls": [{"function": {"name": "read", "arguments": '{"path": "a.py"}'}}]
                }
            }]
        }
        ant = {"content": [{"type": "tool_use", "name": "edit", "input": {"path": "b.py", "old": "1", "new": "2"}}]}
        gem = {"candidates": [{"content": {"parts": [{"functionCall": {"name": "run_tests", "args": {"test_dir": "tests"}}}]}}]}

        self.assertEqual(parse_openai_tool_calls(oai)[0].arguments["path"], "a.py")
        self.assertEqual(parse_anthropic_tool_calls(ant)[0].name, "edit")
        self.assertEqual(parse_gemini_tool_calls(gem)[0].name, "run_tests")
        self.assertEqual(parse_any_tool_calls(oai)[0].name, "read")
        self.assertEqual(parse_any_tool_calls(ant)[0].name, "edit")
        self.assertEqual(parse_any_tool_calls(gem)[0].name, "run_tests")
        self.assertEqual(parse_any_tool_calls('<tool_call>{"name": "undo", "arguments": {}}</tool_call>')[0].name, "undo")

    def test_lsp_jsonrpc_framing_roundtrip(self) -> None:
        frame = encode_lsp_message({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
        self.assertTrue(frame.startswith(b"Content-Length: "))

        server_code = (
            "import json, sys\n"
            "while True:\n"
            "    length = 0\n"
            "    while True:\n"
            "        line = sys.stdin.buffer.readline()\n"
            "        if not line:\n"
            "            sys.exit(0)\n"
            "        s = line.decode('ascii').strip()\n"
            "        if not s:\n"
            "            break\n"
            "        if s.lower().startswith('content-length:'):\n"
            "            length = int(s.split(':', 1)[1].strip())\n"
            "    body = sys.stdin.buffer.read(length)\n"
            "    req = json.loads(body.decode('utf-8'))\n"
            "    resp = json.dumps({'jsonrpc': '2.0', 'id': req['id'], 'result': {'capabilities': {'hoverProvider': True}}}).encode('utf-8')\n"
            "    sys.stdout.buffer.write(f'Content-Length: {len(resp)}\\r\\n\\r\\n'.encode('ascii') + resp)\n"
            "    sys.stdout.buffer.flush()\n"
        )

        async def _run() -> None:
            client = LSPJsonRpcClient([sys.executable, "-c", server_code], timeout=5.0)
            await client.start()
            try:
                out = await client.initialize("file:///tmp")
                self.assertTrue(out["result"]["capabilities"]["hoverProvider"])
            finally:
                await client.close()

        asyncio.run(_run())

    def test_hooks_manager(self) -> None:
        hm = HookManager()
        log = []
        hm.register("pre_tool", lambda payload: log.append(payload["name"]))
        hm.emit("pre_tool", {"name": "edit"})
        self.assertEqual(log, ["edit"])
        self.assertEqual(hm.events(), ["pre_tool"])

    def test_skills_loader_frontmatter(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            skill_dir = Path(td) / "review"
            skill_dir.mkdir()
            (skill_dir / "SKILL.md").write_text(
                "---\nname: code-review\ndescription: Strict Python review\n---\n# Checklist\n- Check edge cases.\n",
                encoding="utf-8",
            )
            skills = load_skills(Path(td))
            self.assertEqual(len(skills), 1)
            self.assertEqual(skills[0].name, "code-review")
            self.assertIn("Check edge cases.", skills[0].body)


if __name__ == "__main__":
    unittest.main()

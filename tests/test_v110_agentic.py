from __future__ import annotations

"""test_v110_agentic.py — Unit tests for DeepSeek Code v1.1.0 agentic modules."""

import asyncio
import sys
import tempfile
import unittest
from pathlib import Path

from core.agent_loop import AgentLoop, parse_tool_call
from core.plugins.mcp_stdio import MCPStdioClient
from core.tools.diff_edit import DiffEditor


class TestV110Agentic(unittest.TestCase):
    def test_diff_editor_write_replace_and_undo(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            target = Path(td) / "demo.py"
            editor = DiffEditor()

            dry = editor.apply_write(target, "x = 1\n", dry_run=True)
            self.assertFalse(dry.applied)
            self.assertFalse(target.exists())
            self.assertIn("+x = 1", dry.diff)

            wrote = editor.apply_write(target, "x = 1\n")
            self.assertTrue(wrote.applied)
            self.assertEqual(target.read_text(encoding="utf-8"), "x = 1\n")

            edited = editor.apply_replace(target, "x = 1", "x = 42")
            self.assertTrue(edited.applied)
            self.assertIn("-x = 1", edited.diff)
            self.assertIn("+x = 42", edited.diff)

            u1 = editor.undo()
            self.assertTrue(u1["undone"])
            self.assertEqual(target.read_text(encoding="utf-8"), "x = 1\n")

            u2 = editor.undo()
            self.assertTrue(u2["undone"])
            self.assertFalse(target.exists())

    def test_parse_tool_call(self) -> None:
        raw = 'Thinking...\n<tool_call>{"name": "read", "arguments": {"path": "a.py"}}</tool_call>'
        call = parse_tool_call(raw)
        self.assertIsNotNone(call)
        assert call is not None
        self.assertEqual(call.name, "read")
        self.assertEqual(call.arguments["path"], "a.py")
        self.assertIsNone(parse_tool_call("Just a normal answer"))

    def test_agent_loop_read_edit_and_finish(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ws = Path(td)
            (ws / "hello.txt").write_text("hello world\n", encoding="utf-8")

            responses = iter([
                '<tool_call>{"name": "read", "arguments": {"path": "hello.txt"}}</tool_call>',
                '<tool_call>{"name": "edit", "arguments": {"path": "hello.txt", "old": "world", "new": "deepseek"}}</tool_call>',
                "Done updating hello.txt.",
            ])
            loop = AgentLoop(llm_fn=lambda _msgs: next(responses), workspace=ws)
            res = loop.run("Change world to deepseek")
            self.assertTrue(res.completed)
            self.assertEqual(res.final_answer, "Done updating hello.txt.")
            self.assertEqual(len(res.steps), 3)
            self.assertEqual((ws / "hello.txt").read_text(encoding="utf-8"), "hello deepseek\n")

    def test_agent_loop_respects_approval_denial(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ws = Path(td)
            responses = iter([
                '<tool_call>{"name": "write", "arguments": {"path": "blocked.txt", "content": "nope"}}</tool_call>',
                "Skipped blocked write.",
            ])
            loop = AgentLoop(
                llm_fn=lambda _msgs: next(responses),
                workspace=ws,
                approval_fn=lambda call: call.name != "write",
            )
            res = loop.run("Write blocked file")
            self.assertTrue(res.completed)
            self.assertFalse((ws / "blocked.txt").exists())
            self.assertFalse(res.steps[0].approved)

    def test_mcp_stdio_client_with_echo_server(self) -> None:
        server_code = (
            "import json, sys\n"
            "for line in sys.stdin:\n"
            "    req = json.loads(line)\n"
            "    m = req.get('method')\n"
            "    if m == 'tools/list':\n"
            "        res = {'tools': [{'name': 'ping'}]}\n"
            "    else:\n"
            "        res = {'echo': req.get('params')}\n"
            "    sys.stdout.write(json.dumps({'jsonrpc': '2.0', 'id': req['id'], 'result': res}) + '\\n')\n"
            "    sys.stdout.flush()\n"
        )

        async def _run() -> None:
            client = MCPStdioClient([sys.executable, "-c", server_code], timeout=5.0)
            await client.start()
            try:
                tools = await client.list_tools()
                self.assertEqual(tools[0]["name"], "ping")
                out = await client.call_tool("ping", {"x": 1})
                self.assertEqual(out["result"]["echo"]["name"], "ping")
            finally:
                await client.close()

        asyncio.run(_run())


if __name__ == "__main__":
    unittest.main()

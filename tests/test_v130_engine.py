from __future__ import annotations

"""test_v130_engine.py — Tests for v1.3.0 AutonomyEngine, native tool schemas, and provider safeguards."""

import asyncio
import tempfile
import unittest
from pathlib import Path

from core.autonomy_engine import AutonomyEngine
from core.providers.anthropic import AnthropicProvider
from core.providers.base import ProviderConfig
from core.providers.gemini import GeminiProvider
from core.providers.local import LocalOllamaProvider
from core.tool_schemas import TOOL_SPECS, to_anthropic_tools, to_gemini_tools, to_openai_tools


class TestV130Engine(unittest.TestCase):
    def test_native_tool_schemas_all_providers(self) -> None:
        expected = len(TOOL_SPECS)
        self.assertGreaterEqual(expected, 9)
        oai = to_openai_tools()
        ant = to_anthropic_tools()
        gem = to_gemini_tools()
        self.assertEqual(len(oai), expected)
        self.assertEqual(oai[0]["type"], "function")
        self.assertEqual(len(ant), expected)
        self.assertIn("input_schema", ant[0])
        self.assertEqual(len(gem[0]["functionDeclarations"]), expected)

    def test_autonomy_engine_edit_and_run_tests_loop(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ws = Path(td)
            (ws / "DEEPSEEK.md").write_text("Keep functions pure.", encoding="utf-8")
            (ws / "calc.py").write_text("def add(a, b):\n    return a - b\n", encoding="utf-8")
            tdir = ws / "tests"
            tdir.mkdir()
            (tdir / "test_calc.py").write_text(
                "import unittest\nfrom calc import add\n"
                "class T(unittest.TestCase):\n"
                "    def test_add(self):\n"
                "        self.assertEqual(add(2, 3), 5)\n",
                encoding="utf-8",
            )

            seen_system: list[str] = []
            responses = iter([
                '<tool_call>{"name": "edit", "arguments": {"path": "calc.py", "old": "return a - b", "new": "return a + b"}}</tool_call>',
                '<tool_call>{"name": "run_tests", "arguments": {}}</tool_call>',
                "Fixed add() and all tests pass.",
            ])

            def fake_llm(messages: list[dict[str, str]]) -> str:
                if messages and messages[0]["role"] == "system" and not seen_system:
                    seen_system.append(messages[0]["content"])
                return next(responses)

            engine = AutonomyEngine(llm_fn=fake_llm, workspace=ws)
            res = engine.run_task("Fix failing test in calc.py")
            self.assertTrue(res.completed)
            self.assertEqual(len(res.steps), 3)
            self.assertIn("[PASS]", str(res.steps[1].tool_result))
            self.assertIn("Keep functions pure.", seen_system[0])
            self.assertIn("calc.py", seen_system[0])

    def test_providers_missing_key_error_gracefully(self) -> None:
        async def _check() -> None:
            ap = AnthropicProvider(ProviderConfig(name="anthropic", api_key=""))
            gp = GeminiProvider(ProviderConfig(name="gemini", api_key=""))
            lp = LocalOllamaProvider(ProviderConfig(name="local"))
            self.assertFalse(await ap.initialize())
            self.assertFalse(await gp.initialize())
            chunks_a = [c async for c in ap.ask("hi")]
            chunks_g = [c async for c in gp.ask("hi")]
            self.assertEqual(chunks_a[0].type, "error")
            self.assertEqual(chunks_g[0].type, "error")
            self.assertIn("codellama", await lp.list_models())

        asyncio.run(_check())


if __name__ == "__main__":
    unittest.main()

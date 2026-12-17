from __future__ import annotations

"""test_v120_pro.py — Unit tests for DeepSeek Code v1.2.0 modules."""

import subprocess
import tempfile
import unittest
from pathlib import Path

from core.intelligence.repo_map import build_repo_map
from core.project_rules import find_project_rule_files, load_project_rules
from core.tools.git_checkpoint import create_checkpoint, diff_stat, list_checkpoints
from core.tools.test_runner import run_unittest_suite


class TestV120Pro(unittest.TestCase):
    def test_project_rules_discovery_and_merge(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / ".git").mkdir()
            (root / "DEEPSEEK.md").write_text("Always use type hints.", encoding="utf-8")
            sub = root / "pkg"
            sub.mkdir()
            (sub / "AGENTS.md").write_text("Keep modules cohesive.", encoding="utf-8")

            files = find_project_rule_files(sub)
            self.assertEqual([f.name for f in files], ["AGENTS.md", "DEEPSEEK.md"])
            merged = load_project_rules(sub)
            self.assertIn("Keep modules cohesive.", merged)
            self.assertIn("Always use type hints.", merged)

    def test_repo_map_extracts_symbols_and_skips_ignored_dirs(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "app.py").write_text("class Engine:\n    pass\n\ndef run():\n    pass\n", encoding="utf-8")
            ignored = root / "__pycache__"
            ignored.mkdir()
            (ignored / "noise.py").write_text("x = 1\n", encoding="utf-8")

            rmap = build_repo_map(root)
            self.assertIn("app.py", rmap)
            self.assertIn("Engine", rmap)
            self.assertIn("run", rmap)
            self.assertNotIn("noise.py", rmap)

    def test_test_runner_reports_pass_and_fail(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            tdir = root / "tests"
            tdir.mkdir()
            (tdir / "test_ok.py").write_text(
                "import unittest\nclass T(unittest.TestCase):\n    def test_a(self):\n        self.assertEqual(1, 1)\n",
                encoding="utf-8",
            )
            ok = run_unittest_suite(cwd=root)
            self.assertTrue(ok.passed)
            self.assertEqual(ok.ran_count, 1)

            (tdir / "test_bad.py").write_text(
                "import unittest\nclass F(unittest.TestCase):\n    def test_fail(self):\n        self.assertEqual(1, 2)\n",
                encoding="utf-8",
            )
            bad = run_unittest_suite(cwd=root)
            self.assertFalse(bad.passed)
            self.assertTrue(len(bad.failures) >= 1)

    def test_git_checkpoint_lifecycle(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            subprocess.run(["git", "init"], cwd=root, check=True, capture_output=True)
            subprocess.run(["git", "config", "user.email", "t@example.com"], cwd=root, check=True, capture_output=True)
            subprocess.run(["git", "config", "user.name", "Test"], cwd=root, check=True, capture_output=True)
            f = root / "a.txt"
            f.write_text("v1\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=root, check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "init"], cwd=root, check=True, capture_output=True)

            f.write_text("v2\n", encoding="utf-8")
            self.assertIn("a.txt", diff_stat(root))
            cp = create_checkpoint("cp-1", cwd=root)
            self.assertTrue(cp["created"])
            self.assertTrue(any("cp-1" in line for line in list_checkpoints(root)))
            self.assertEqual(f.read_text(encoding="utf-8"), "v2\n")


if __name__ == "__main__":
    unittest.main()

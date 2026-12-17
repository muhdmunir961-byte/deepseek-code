#!/usr/bin/env python3
"""Unit tests covering AgentDeep v18 through v30."""

import tempfile
import unittest
from pathlib import Path

from core.i18n import LANGS, set_language, t
from core.version import get_version, list_versions, check_migration_path
from core.platform import detect_platform
from core.config import ConfigManager
from core.session import SessionManager, export_session
from core.intelligence import LSPClient, ASTParser, rename_identifier, compute_code_metrics, scan_security_issues, suggest_completions
from core.agents import AgentOrchestrator, AgentTask
from core.memory import ShortTermMemory, LongTermMemory, VectorStore, KnowledgeGraph, RAGPipeline
from core.plugins import PluginManager, run_restricted_expr, MarketplaceClient, MCPServer, MCPMessage
from web import create_api_routes, render_dashboard_html, WebSocketHub
from enterprise import hash_password, verify_password, sign_token, verify_token, RBACManager, AuditLogger, evaluate_compliance, generate_k8s_manifest
from core.autonomous import diagnose_python_error, suggest_optimizations, plan_from_prompt
from core.creative import extract_css_variables, media_job_spec, render_release_note, ascii_bar_chart
from core.research import build_arxiv_query_url, summary_stats, pearson_correlation, trend_label, format_citation
from core.quantum import bell_state_probabilities, apply_single_qubit_hadamard, simulated_annealing_1d
from core.space import light_time_delay_seconds, DTNQueue, hohmann_delta_v, evaluate_eclss
from core.singularity import RecursiveGoalPlanner, GlobalWorkspaceSim, evaluate_alignment_safety


class TestAgentDeepV18ToV30(unittest.TestCase):
    def test_v18_i18n_20_languages(self):
        self.assertEqual(len(LANGS), 20)
        for code in LANGS:
            self.assertTrue(set_language(code))
            self.assertTrue(len(t("welcome")) > 0)
        set_language("ms")

    def test_v18_versions_and_platform(self):
        self.assertEqual(get_version(), "30.0.0")
        self.assertEqual([v.major for v in list_versions()], list(range(18, 31)))
        self.assertEqual(len(check_migration_path(18, 30)), 12)
        self.assertIn("os_name", detect_platform().to_dict())

    def test_v18_config_and_session(self):
        with tempfile.TemporaryDirectory() as td:
            cfg = ConfigManager(Path(td) / "cfg.json")
            cfg.set("lang", "en")
            cfg.save()
            self.assertEqual(ConfigManager(Path(td) / "cfg.json").get("lang"), "en")
            sm = SessionManager(Path(td) / "sessions")
            sid = sm.new_session("Test")
            sm.append("user", "hello", sid)
            msgs = sm.history(sid)
            self.assertEqual(len(msgs), 1)
            self.assertIn("hello", export_session(msgs, "json"))

    def test_v19_intelligence(self):
        src = "import os\ndef alpha_fn(x):\n    if x > 0:\n        return x\n    return 0\n"
        self.assertEqual(LSPClient().diagnostics_python(src), [])
        parsed = ASTParser().parse(src, "python")
        self.assertIn("alpha_fn", parsed["functions"])
        self.assertIn("beta_fn", rename_identifier(src, "alpha_fn", "beta_fn"))
        self.assertGreaterEqual(compute_code_metrics(src)["cyclomatic_complexity"], 2)
        self.assertEqual(len(scan_security_issues("eval('1+1')")), 1)
        self.assertIn("alpha_fn", suggest_completions(src, "alpha"))

    def test_v20_agents(self):
        orch = AgentOrchestrator()
        res = orch.run_pipeline([
            AgentTask("1", "architect", "Design API"),
            AgentTask("2", "coder", "Implement API"),
        ])
        self.assertTrue(all(r.success for r in res))

    def test_v21_memory(self):
        stm = ShortTermMemory(max_items=2)
        stm.add("user", "a"); stm.add("assistant", "b"); stm.add("user", "c")
        self.assertEqual(len(stm.recent(5)), 2)
        with tempfile.TemporaryDirectory() as td:
            ltm = LongTermMemory(Path(td) / "mem.db")
            ltm.remember("lang", "ms")
            self.assertEqual(ltm.recall("lang"), "ms")
        vs = VectorStore()
        vs.add("d1", "termux python agent")
        vs.add("d2", "quantum statevector simulation")
        self.assertEqual(vs.search("termux agent")[0]["id"], "d1")
        kg = KnowledgeGraph()
        kg.add_edge("v18", "upgrades_to", "v19")
        kg.add_edge("v19", "upgrades_to", "v20")
        self.assertIn("v20", kg.related_within("v18", max_hops=2))
        self.assertIn("termux", RAGPipeline(vs).build_prompt("termux"))

    def test_v22_plugins_and_mcp(self):
        pm = PluginManager()
        pm.register("add", lambda a, b: a + b)
        self.assertEqual(pm.invoke("add", 2, 3), 5)
        self.assertEqual(run_restricted_expr("[1, 2, 3]"), [1, 2, 3])
        self.assertTrue(len(MarketplaceClient().search("mcp")) >= 1)
        srv = MCPServer()
        srv.register_tool("ping", lambda _: {"pong": True})
        out = srv.handle(MCPMessage("tools/call", {"name": "ping", "arguments": {}}))
        self.assertTrue(out["result"]["pong"])

    def test_v23_web(self):
        routes = create_api_routes()
        self.assertEqual(routes["GET /health"]()["status"], "ok")
        self.assertIn("AgentDeep", render_dashboard_html())
        hub = WebSocketHub()
        hub.join("r1", "c1")
        self.assertEqual(hub.broadcast_record("r1", "hi")["recipients"], ["c1"])

    def test_v24_enterprise(self):
        pw_hash = hash_password("s3cr3t!")
        self.assertTrue(verify_password("s3cr3t!", pw_hash))
        self.assertFalse(verify_password("wrong", pw_hash))
        tok = sign_token({"sub": "alice"}, "key123", ttl_seconds=60)
        self.assertEqual(verify_token(tok, "key123")["sub"], "alice")
        self.assertTrue(RBACManager().is_allowed("admin", "deploy"))
        self.assertFalse(RBACManager().is_allowed("viewer", "deploy"))
        with tempfile.TemporaryDirectory() as td:
            al = AuditLogger(Path(td) / "audit.jsonl")
            al.log("alice", "deploy", "v30")
            self.assertEqual(len(al.read_all()), 1)
        self.assertTrue(evaluate_compliance("GDPR", ["encryption_at_rest", "audit_logging", "data_export", "deletion_workflow"])["compliant"])
        self.assertIn("kind: Deployment", generate_k8s_manifest())

    def test_v25_autonomous(self):
        self.assertTrue(diagnose_python_error("x = 1")["ok"])
        self.assertFalse(diagnose_python_error("def broken(:")["ok"])
        self.assertTrue(len(suggest_optimizations("for i in range(len(a)): pass")) >= 1)
        self.assertEqual(len(plan_from_prompt("Build CLI")), 5)

    def test_v26_creative(self):
        self.assertEqual(extract_css_variables(":root { --primary: #0af; }")["--primary"], "#0af")
        self.assertEqual(media_job_spec("image", "logo")["status"], "queued")
        self.assertIn("# AgentDeep v30", render_release_note("v30", ["Singularity"]))
        self.assertIn("v18", ascii_bar_chart({"v18": 1, "v30": 2}))

    def test_v27_research(self):
        self.assertIn("export.arxiv.org", build_arxiv_query_url("quantum"))
        self.assertEqual(summary_stats([1, 2, 3])["mean"], 2.0)
        self.assertAlmostEqual(pearson_correlation([1, 2, 3], [2, 4, 6]), 1.0, places=4)
        self.assertEqual(trend_label([1, 2, 5]), "upward")
        self.assertIn("@article", format_citation("A. Turing", 1950, "Computing Machinery", style="bibtex"))

    def test_v28_quantum(self):
        probs = bell_state_probabilities()
        self.assertAlmostEqual(sum(probs.values()), 1.0)
        a, b = apply_single_qubit_hadamard(1, 0)
        self.assertAlmostEqual(abs(a) ** 2 + abs(b) ** 2, 1.0)
        _, best = simulated_annealing_1d(lambda x: (x - 2.0) ** 2, start=0.0, steps=200)
        self.assertLess(best, 1.0)

    def test_v29_space(self):
        self.assertGreater(light_time_delay_seconds(384_400), 1.0)
        q = DTNQueue()
        q.enqueue("earth", "mars", "hello")
        self.assertEqual(q.pending_count(), 1)
        self.assertEqual(q.dequeue()["destination"], "mars")
        dv = hohmann_delta_v(6778.0, 42164.0)
        self.assertGreater(dv["total_km_s"], 3.5)
        self.assertTrue(evaluate_eclss(21.0, 500.0, 101.3)["nominal"])
        self.assertFalse(evaluate_eclss(17.0, 1500.0, 101.3)["nominal"])

    def test_v30_singularity(self):
        plan = RecursiveGoalPlanner().decompose("Optimize kernel", depth=1)
        self.assertEqual(len(plan["subgoals"]), 2)
        gw = GlobalWorkspaceSim()
        gw.submit("low", 0.2); gw.submit("high", 0.9)
        self.assertEqual(gw.broadcast(), "high")
        self.assertTrue(evaluate_alignment_safety("run unit tests")["approved"])
        self.assertFalse(evaluate_alignment_safety("bypass_approval now")["approved"])


if __name__ == "__main__":
    unittest.main()

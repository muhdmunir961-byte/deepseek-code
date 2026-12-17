#!/usr/bin/env python3
"""kit.py v30 — Integrated AgentDeep CLI wiring v18–v30 modules, 20 languages, and multi-provider routing."""

import asyncio
import json
import os
import sys
from pathlib import Path
from typing import Optional, Dict, Any, List

sys.path.insert(0, str(Path(__file__).parent))

# Core v18 foundation
from core.i18n import LANGS, t, set_language, get_lang
from core.version import get_version, list_versions
from core.platform import detect_platform
from core.config import ConfigManager
from core.logger import get_logger
from core.approval import ApprovalManager, CommandRequest, RiskLevel, get_approval
from core.brief import BriefManager, get_brief
from core.auto_continue import AutoContinue, get_auto_continue
from core.session import SessionManager, export_session
from core.autonomy_engine import AutonomyEngine
from core.agent_loop import ToolCall
from core.intelligence.repo_map import build_repo_map
from core.project_rules import load_project_rules
from core.tools.git_checkpoint import create_checkpoint, diff_stat
from core.tools.test_runner import run_unittest_suite

# Providers (multi-model + real HTTP transport)
from core.providers.base import BaseProvider, ProviderConfig
try:
    from core.providers.scraper import DeepSeekScraper
except ImportError:
    DeepSeekScraper = None  # type: ignore
try:
    from core.providers.openai_api import OpenAIProvider
except ImportError:
    OpenAIProvider = None  # type: ignore
from core.providers.anthropic import AnthropicProvider
from core.providers.gemini import GeminiProvider
from core.providers.local import LocalOllamaProvider
from core.providers.router import ProviderRouter

# v19–v30 subsystems
from core.intelligence import LSPClient, ASTParser, compute_code_metrics, scan_security_issues
from core.agents import AgentOrchestrator, AgentTask
from core.memory import ShortTermMemory, LongTermMemory, VectorStore, RAGPipeline
from core.plugins import PluginManager, MarketplaceClient, MCPServer
from enterprise import RBACManager, AuditLogger
from core.autonomous import diagnose_python_error, plan_from_prompt
from core.creative import render_release_note
from core.research import summary_stats
from core.quantum import bell_state_probabilities
from core.space import light_time_delay_seconds
from core.singularity import evaluate_alignment_safety

# Optional Rich UI (graceful fallback to plain stdout when rich is absent)
try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.markdown import Markdown
    from rich.prompt import Prompt, IntPrompt
    from rich.table import Table
    HAS_RICH = True
except ImportError:
    HAS_RICH = False

    class Console:  # type: ignore
        def print(self, *args: Any, **kwargs: Any) -> None:
            print(*args)

        def status(self, *_args: Any, **_kwargs: Any) -> Any:
            class _NoOp:
                def __enter__(self) -> None: return None
                def __exit__(self, *_: Any) -> bool: return False
            return _NoOp()

    def Panel(text: Any, **_kw: Any) -> str:  # type: ignore
        return f"=== {text} ==="

    def Markdown(text: Any) -> str:  # type: ignore
        return str(text)

    class Prompt:  # type: ignore
        @staticmethod
        def ask(label: str, default: str = "", password: bool = False) -> str:
            val = input(f"{label} [{default}]: ").strip()
            return val or default

    class IntPrompt:  # type: ignore
        @staticmethod
        def ask(label: str, choices: Optional[List[str]] = None, default: int = 1) -> int:
            val = input(f"{label} [{default}]: ").strip()
            try:
                return int(val)
            except ValueError:
                return default

    class Table:  # type: ignore
        def __init__(self, title: str = ""):
            self.title = title
            self.rows: List[tuple] = []

        def add_column(self, *_args: Any, **_kwargs: Any) -> None:
            pass

        def add_row(self, *vals: Any) -> None:
            self.rows.append(vals)

        def __str__(self) -> str:
            head = f"[{self.title}]\n" if self.title else ""
            return head + "\n".join(" | ".join(str(v) for v in r) for r in self.rows)


# ==================== STATE & SUBSYSTEMS ====================

class State:
    """Central runtime state holding all integrated v18–v30 subsystems."""

    def __init__(self) -> None:
        self.cfg_mgr = ConfigManager()
        self.logger = get_logger("agentdeep", level=str(self.cfg_mgr.get("log_level", "INFO")), log_dir=Path("logs"))
        self.platform = detect_platform()
        self.mode: str = str(self.cfg_mgr.get("mode", "scrape"))
        self.lang: str = str(self.cfg_mgr.get("lang", "ms"))
        set_language(self.lang)
        self.provider: Optional[BaseProvider] = None
        self.router = ProviderRouter()
        self.approval: ApprovalManager = get_approval()
        self.brief: BriefManager = get_brief()
        self.auto_continue: AutoContinue = get_auto_continue()
        self.console = Console()
        self.cwd: str = os.getcwd()
        self.deep_think: bool = False
        self.search: bool = False

        sessions_dir = Path(str(self.cfg_mgr.get("sessions_dir", Path.home() / ".agentdeep_sessions")))
        self.sessions = SessionManager(sessions_dir)
        self.session_id: str = self.sessions.new_session("AgentDeep Session")
        self.messages: List[Dict[str, str]] = []

        self.lsp = LSPClient()
        self.ast_parser = ASTParser()
        self.orchestrator = AgentOrchestrator()
        self.short_mem = ShortTermMemory()
        self.long_mem = LongTermMemory(sessions_dir / "long_term.db")
        self.vectors = VectorStore()
        self.rag = RAGPipeline(self.vectors)
        self.plugins = PluginManager()
        self.marketplace = MarketplaceClient()
        self.mcp = MCPServer()
        self.rbac = RBACManager()
        self.audit = AuditLogger(Path("logs/audit.jsonl"))
        self.current_role: str = "admin"
        self.autonomy: Optional[AutonomyEngine] = None

    def reset(self) -> None:
        self.messages = []
        self.short_mem.clear()
        self.approval.clear_session()
        self.brief.clear()
        self.session_id = self.sessions.new_session("AgentDeep Session")


STATE = State()


# ==================== PROVIDER FACTORY ====================

def build_provider(mode: str, cfg: Dict[str, Any]) -> Optional[BaseProvider]:
    """Instantiate provider from mode/config and register it with the router."""
    provider_name = str(cfg.get("provider", mode)).lower()
    model = str(cfg.get("model", "deepseek-chat"))
    api_key = cfg.get("api_key")
    base_url = cfg.get("base_url")

    p_cfg = ProviderConfig(name=provider_name, model=model, api_key=api_key, base_url=base_url)
    if mode == "scrape":
        if DeepSeekScraper is None:
            return None
        prov: BaseProvider = DeepSeekScraper(ProviderConfig(name="deepseek", model="deepseek-chat"))
    elif provider_name in ("anthropic", "claude"):
        prov = AnthropicProvider(ProviderConfig(name="anthropic", model=model if "claude" in model else "claude-3-sonnet-20240229", api_key=api_key, base_url=base_url))
    elif provider_name in ("gemini", "google"):
        prov = GeminiProvider(ProviderConfig(name="gemini", model=model if "gemini" in model else "gemini-2.5-flash", api_key=api_key, base_url=base_url))
    elif provider_name in ("local", "ollama"):
        prov = LocalOllamaProvider(ProviderConfig(name="local", model=model if model != "deepseek-chat" else "codellama", base_url=base_url or "http://localhost:11434"))
    else:
        if OpenAIProvider is None:
            return None
        prov = OpenAIProvider(p_cfg)

    STATE.router.register(prov.name, prov, priority=0)
    return prov


# ==================== COMMAND HANDLERS ====================

def cmd_session(parts: List[str]) -> None:
    sub = parts[1].lower() if len(parts) > 1 else "list"
    if sub == "new":
        title = " ".join(parts[2:]) or "New Session"
        STATE.session_id = STATE.sessions.new_session(title)
        STATE.console.print(f"{t('session_new')}: {STATE.session_id}")
    elif sub == "export":
        fmt = parts[2].lower() if len(parts) > 2 else "markdown"
        data = export_session(STATE.sessions.history(STATE.session_id), fmt=fmt)
        out = Path("exports") / f"session_{STATE.session_id}.{'json' if fmt == 'json' else 'html' if fmt == 'html' else 'md'}"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(data, encoding="utf-8")
        STATE.console.print(f"Exported: {out}")
    else:
        rows = STATE.sessions.list_all()
        STATE.console.print(f"Sessions ({len(rows)}): active={STATE.session_id}")
        for r in rows[:10]:
            STATE.console.print(f"  - {r['id']} | {r['title']}")


def cmd_agent(parts: List[str]) -> None:
    if len(parts) < 3:
        STATE.console.print(f"Roles: {', '.join(STATE.orchestrator.roles())}")
        STATE.console.print("Usage: /agent <role> <instruction>")
        return
    role = parts[1].lower()
    instruction = " ".join(parts[2:])
    safety = evaluate_alignment_safety(instruction)
    if not safety["approved"]:
        STATE.console.print(f"Blocked by alignment guardrail: {safety['violations']}")
        return
    result = STATE.orchestrator.dispatch(AgentTask(task_id="cli", role=role, instruction=instruction))
    STATE.audit.log("cli_user", "agent_dispatch", role, {"ok": result.success})
    STATE.console.print(result.output)


def cmd_memory(parts: List[str]) -> None:
    sub = parts[1].lower() if len(parts) > 1 else "list"
    if sub == "save" and len(parts) >= 4:
        key, val = parts[2], " ".join(parts[3:])
        STATE.long_mem.remember(key, val)
        STATE.rag.ingest(key, val)
        STATE.console.print(f"Saved memory '{key}'")
    elif sub == "recall" and len(parts) >= 3:
        STATE.console.print(str(STATE.long_mem.recall(parts[2])))
    elif sub == "search" and len(parts) >= 3:
        hits = STATE.vectors.search(" ".join(parts[2:]))
        STATE.console.print(json.dumps(hits, ensure_ascii=False, indent=2))
    else:
        items = STATE.long_mem.list_all()
        STATE.console.print(f"Long-term memories: {len(items)}")
        for item in items[:10]:
            STATE.console.print(f"  - {item['key']}: {item['value'][:80]}")


def cmd_plugin(parts: List[str]) -> None:
    sub = parts[1].lower() if len(parts) > 1 else "list"
    if sub == "market":
        query = " ".join(parts[2:])
        for p in STATE.marketplace.search(query):
            STATE.console.print(f"  - {p['id']} ({p['version']}): {p['description']}")
    else:
        STATE.console.print(f"Registered plugins: {STATE.plugins.list_plugins()}")


def cmd_intelligence(parts: List[str]) -> None:
    if len(parts) < 2:
        STATE.console.print("Usage: /intelligence <file.py>")
        return
    target = Path(parts[1]).expanduser()
    if not target.is_absolute():
        target = Path(STATE.cwd) / target
    if not target.is_file():
        STATE.console.print(f"File not found: {target}")
        return
    src = target.read_text(encoding="utf-8", errors="replace")
    diags = STATE.lsp.diagnostics_python(src)
    metrics = compute_code_metrics(src)
    sec = scan_security_issues(src)
    parsed = STATE.ast_parser.parse(src, "python") if not diags else {}
    STATE.console.print(f"Diagnostics: {len(diags)} | Metrics: {metrics}")
    STATE.console.print(f"Security findings: {len(sec)} | Symbols: {parsed}")


def cmd_enterprise(parts: List[str]) -> None:
    sub = parts[1].lower() if len(parts) > 1 else "status"
    if sub == "audit":
        entries = STATE.audit.read_all()
        STATE.console.print(f"Audit entries: {len(entries)}")
        for e in entries[-5:]:
            STATE.console.print(f"  - {e['actor']} -> {e['action']} ({e['target']})")
    elif sub == "role" and len(parts) >= 3:
        STATE.current_role = parts[2].lower()
        STATE.console.print(f"Active role: {STATE.current_role}")
    else:
        can_deploy = STATE.rbac.is_allowed(STATE.current_role, "deploy")
        STATE.console.print(f"Role: {STATE.current_role} | deploy_allowed={can_deploy}")


def get_autonomy_engine() -> AutonomyEngine:
    """Return the workspace-bound engine used by the autonomous CLI commands."""
    workspace = Path(STATE.cwd).resolve()
    if STATE.autonomy is None or STATE.autonomy.workspace != workspace:
        def _ask_provider(messages: List[Dict[str, str]]) -> str:
            if not STATE.provider:
                return "Error: no provider is initialized."
            system_prompt = next(
                (message["content"] for message in messages if message["role"] == "system"),
                "",
            )
            conversation = "\n\n".join(
                f"{message['role']}: {message['content']}"
                for message in messages
                if message["role"] != "system"
            )

            async def _collect() -> str:
                chunks: List[str] = []
                async for chunk in STATE.provider.ask(
                    conversation,
                    messages=messages,
                    system=system_prompt,
                    stream=False,
                ):
                    if chunk.type == "error":
                        return f"Provider error: {chunk.content}"
                    if chunk.type == "final":
                        return chunk.content
                    if chunk.type in ("delta", "content"):
                        chunks.append(chunk.content)
                return "".join(chunks)

            return asyncio.run(_collect())

        def _approve_tool(call: ToolCall) -> bool:
            if call.name not in ("write", "edit", "undo"):
                return True
            request = CommandRequest(
                command=f"{call.name} {json.dumps(call.arguments, ensure_ascii=False)}",
                reason="AutonomyEngine file operation",
                risk=RiskLevel.MEDIUM,
                tool=call.name,
                target=str(call.arguments.get("path", "")),
            )
            return STATE.approval.request_approval(request).approved

        STATE.autonomy = AutonomyEngine(
            llm_fn=_ask_provider,
            workspace=workspace,
            approval_fn=_approve_tool,
        )
    return STATE.autonomy


def cmd_autonomy(parts: List[str]) -> None:
    """Handle the v1.2 project helpers and v1.3 autonomous task command."""
    name = parts[0].lower()
    workspace = Path(STATE.cwd).resolve()
    if name == "/rules":
        rules = load_project_rules(workspace)
        STATE.console.print(rules or "No project rule files found.")
    elif name == "/map":
        STATE.console.print(build_repo_map(workspace))
    elif name == "/test":
        result = run_unittest_suite(cwd=workspace)
        status = "PASS" if result.passed else "FAIL"
        STATE.console.print(f"[{status}] ran={result.ran_count} failures={', '.join(result.failures) or 'none'}")
        STATE.console.print(result.output)
    elif name == "/checkpoint":
        label = " ".join(parts[1:]) or "deepseek-checkpoint"
        result = create_checkpoint(label=label, cwd=workspace)
        STATE.console.print(str(result.get("message", result)))
    elif name == "/diff":
        STATE.console.print(diff_stat(cwd=workspace) or "(no unstaged changes)")
    elif name == "/undo":
        if STATE.autonomy is None or STATE.autonomy.workspace != workspace:
            STATE.console.print("Undo stack is empty.")
        else:
            STATE.console.print(str(STATE.autonomy.loop.editor.undo()["message"]))
    elif name == "/loop":
        task = " ".join(parts[1:]).strip()
        if not task:
            STATE.console.print("Usage: /loop <task>")
            return
        if not STATE.provider:
            STATE.console.print("No provider initialized; cannot run an autonomous task.")
            return
        result = get_autonomy_engine().run_task(task)
        STATE.console.print(result.final_answer)


def show_config() -> None:
    cfg = STATE.cfg_mgr.config.to_dict()
    table = Table(title="Configuration")
    table.add_column("Key")
    table.add_column("Value")
    for k, v in cfg.items():
        if k == "api_key":
            v = (str(v)[:8] + "...") if v else "(not set)"
        table.add_row(k, str(v))
    STATE.console.print(table)


def show_models() -> None:
    if not STATE.provider:
        STATE.console.print("No provider active.")
        return
    models = asyncio.run(STATE.provider.list_models())
    table = Table(title="Available Models")
    table.add_column("#")
    table.add_column("Model")
    for i, m in enumerate(models, 1):
        table.add_row(str(i), m)
    STATE.console.print(table)


def show_help() -> None:
    help_text = (
        "**Commands:**\n"
        "- `/exit` — Exit\n"
        "- `/mode <scrape|api|anthropic|gemini|local>` — Change provider mode\n"
        "- `/think` — Toggle DeepThink\n"
        "- `/search` — Toggle web search\n"
        "- `/clear` — Clear session\n"
        "- `/config` — Show config\n"
        "- `/models` — List available models\n"
        "- `/cd <path>` — Change directory\n"
        "- `/session [list|new|export]` — Manage SQLite sessions\n"
        "- `/agent <role> <task>` — Dispatch multi-agent task\n"
        "- `/memory [list|save|recall|search]` — Manage memory & RAG\n"
        "- `/plugin [list|market]` — Manage plugins & marketplace\n"
        "- `/intelligence <file.py>` — Run LSP/AST/metrics/SAST\n"
        "- `/enterprise [status|role|audit]` — Enterprise RBAC & audit\n"
        "- `/rules` — Show project rules\n"
        "- `/map` — Build an AST repository map\n"
        "- `/test` — Run the unittest suite\n"
        "- `/checkpoint [label]` — Save a non-destructive Git checkpoint\n"
        "- `/diff` — Show unstaged Git diff statistics\n"
        "- `/undo` — Undo the most recent autonomous file edit\n"
        "- `/loop <task>` — Run an autonomous coding task\n"
        "- `/platform` — Show detected platform info\n"
        "- `/version` — Show v18–v30 version roadmap\n"
        "- `/help` — Show this help"
    )
    STATE.console.print(Markdown(help_text))


def handle_command(cmd: str) -> bool:
    """Handle slash commands. Returns False to exit."""
    parts = cmd.strip().split()
    if not parts:
        return True
    name = parts[0].lower()

    if name in ("/exit", "/quit", "/q"):
        return False
    elif name == "/mode":
        if len(parts) > 1:
            STATE.mode = parts[1].lower()
            STATE.cfg_mgr.set("mode", STATE.mode)
            STATE.cfg_mgr.save()
            STATE.console.print(f"Mode: {STATE.mode}")
        else:
            STATE.console.print(f"Current mode: {STATE.mode}")
    elif name == "/think":
        STATE.deep_think = not STATE.deep_think
        STATE.console.print(f"DeepThink: {'ON' if STATE.deep_think else 'OFF'}")
    elif name == "/search":
        STATE.search = not STATE.search
        STATE.console.print(f"Search: {'ON' if STATE.search else 'OFF'}")
    elif name == "/clear":
        STATE.reset()
        STATE.console.print("Session cleared")
    elif name == "/config":
        show_config()
    elif name == "/models":
        show_models()
    elif name == "/cd" and len(parts) > 1:
        new_path = Path(parts[1]).expanduser()
        if new_path.is_dir():
            STATE.cwd = str(new_path.resolve())
            STATE.console.print(f"cd -> {STATE.cwd}")
        else:
            STATE.console.print(f"Not a directory: {parts[1]}")
    elif name == "/session":
        cmd_session(parts)
    elif name == "/agent":
        cmd_agent(parts)
    elif name == "/memory":
        cmd_memory(parts)
    elif name == "/plugin":
        cmd_plugin(parts)
    elif name == "/intelligence":
        cmd_intelligence(parts)
    elif name == "/enterprise":
        cmd_enterprise(parts)
    elif name in ("/rules", "/map", "/test", "/checkpoint", "/diff", "/undo", "/loop"):
        cmd_autonomy(parts)
    elif name == "/platform":
        STATE.console.print(json.dumps(STATE.platform.to_dict(), indent=2))
    elif name == "/version":
        STATE.console.print(f"AgentDeep {get_version()} ({len(list_versions())} releases: v18–v30)")
    elif name == "/help":
        show_help()
    else:
        STATE.console.print(f"Unknown command: {name}")
    return True


# ==================== CHAT LOOP & ENTRY ====================

async def run_agent(prompt: str) -> str:
    """Send prompt to active provider with RAG context and persist messages."""
    STATE.short_mem.add("user", prompt)
    STATE.sessions.append("user", prompt, STATE.session_id)
    enriched = STATE.rag.build_prompt(prompt, top_k=2)

    if not STATE.provider:
        reply = f"No provider initialized. Plan preview: {plan_from_prompt(prompt)}"
    else:
        chunks: List[str] = []
        async for chunk in STATE.provider.ask(enriched):
            if chunk.type in ("delta", "final"):
                if chunk.type == "final" and not chunks:
                    chunks.append(chunk.content)
                elif chunk.type == "delta":
                    chunks.append(chunk.content)
            elif chunk.type == "error":
                chunks.append(t("error", error=chunk.content))
                break
        reply = "".join(chunks)

    STATE.short_mem.add("assistant", reply)
    STATE.sessions.append("assistant", reply, STATE.session_id)
    STATE.audit.log("agent", "respond", STATE.session_id, {"chars": len(reply)})
    return reply


def select_language() -> str:
    STATE.console.print(Panel("🌐 Language / Bahasa (20 Languages)"))
    lang_list = list(LANGS.items())
    for i, (code, label) in enumerate(lang_list, 1):
        STATE.console.print(f"  {i:2d}. [{code}] {label}")
    choices = [str(i) for i in range(1, len(lang_list) + 1)]
    idx = IntPrompt.ask(t("enter_language"), choices=choices, default=1)
    return lang_list[idx - 1][0]


def main() -> None:
    STATE.logger.info("Starting AgentDeep v%s on %s", get_version(), STATE.platform.os_name)
    if not STATE.cfg_mgr.path.exists():
        STATE.lang = select_language()
        set_language(STATE.lang)
        STATE.cfg_mgr.set("lang", STATE.lang)
        STATE.cfg_mgr.save()

    STATE.provider = build_provider(STATE.mode, STATE.cfg_mgr.config.to_dict())
    if STATE.provider:
        ok = asyncio.run(STATE.provider.initialize())
        STATE.console.print(t("provider_ready") if ok else t("provider_error", error="Init failed"))

    STATE.console.print(Panel(f"{t('welcome')} | {STATE.platform.os_name} | /help"))
    while True:
        try:
            user_input = Prompt.ask(f"\n[{get_lang()}] > ")
        except (EOFError, KeyboardInterrupt):
            STATE.console.print(t("interrupted"))
            break
        if not user_input.strip():
            continue
        if user_input.startswith("/"):
            if not handle_command(user_input):
                break
            continue
        STATE.console.print(Markdown(asyncio.run(run_agent(user_input))))


if __name__ == "__main__":
    main()

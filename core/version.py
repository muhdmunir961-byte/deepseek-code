#!/usr/bin/env python3
"""AgentDeep release version and internal capability-generation registry."""

from dataclasses import dataclass, field
from typing import Dict, List, Optional

CURRENT_VERSION = "1.4.0"
MIN_PYTHON = (3, 8)


@dataclass(frozen=True)
class VersionInfo:
    major: int
    codename: str
    title: str
    features: List[str] = field(default_factory=list)
    modules: List[str] = field(default_factory=list)


VERSION_HISTORY: Dict[int, VersionInfo] = {
    18: VersionInfo(18, "Foundation", "Core + 3 Modes + 20 Languages",
                    ["3 provider modes (Scraping, API, Custom)", "20 languages", "Approval system",
                     "Brief table", "Auto-continue", "SQLite session storage", "Platform detection"],
                    ["core.i18n", "core.platform", "core.config", "core.logger", "core.session", "core.tools"]),
    19: VersionInfo(19, "Intelligence", "LSP + AST + Testing + SAST",
                    ["LSP client", "AST parser", "Refactoring tools", "Code metrics", "SAST security scanner", "AI completion"],
                    ["core.intelligence"]),
    20: VersionInfo(20, "Multi-Agent", "Orchestrator + Specialized Roles",
                    ["Agent orchestrator", "Coder/Reviewer/Tester/Documenter/Architect roles", "Task queue", "YAML/JSON workflows"],
                    ["core.agents"]),
    21: VersionInfo(21, "Memory", "Vector DB + Knowledge Graph + RAG",
                    ["Short-term & long-term memory", "SQLite vector store", "Knowledge graph", "RAG pipeline"],
                    ["core.memory"]),
    22: VersionInfo(22, "Plugins", "Plugin API + Sandbox + MCP",
                    ["Plugin loader & manager", "Hot reload", "Sandboxed execution", "Marketplace client", "MCP protocol"],
                    ["core.plugins"]),
    23: VersionInfo(23, "Web & Cloud", "Web UI + REST/WebSocket API",
                    ["REST API (FastAPI/stdlib)", "WebSocket server", "Web dashboard", "Team workspaces"],
                    ["web"]),
    24: VersionInfo(24, "Enterprise", "Auth + RBAC + Audit + Compliance",
                    ["PBKDF2 auth & HMAC tokens", "TOTP 2FA", "RBAC", "Append-only audit log", "GDPR/SOC2/HIPAA checks"],
                    ["enterprise"]),
    25: VersionInfo(25, "Autonomous", "Self-Healing + Auto-Optimize",
                    ["Syntax/error self-healing", "Auto-refactor suggestions", "Natural language coding planner"],
                    ["core.autonomous"]),
    26: VersionInfo(26, "Creative", "Design Tokens + Media + Content",
                    ["Design token extraction", "Media generation adapters", "Content templates", "Data visualization"],
                    ["core.creative"]),
    27: VersionInfo(27, "Research", "Academic Search + Stats + Citations",
                    ["arXiv search client", "Descriptive stats & correlation", "Research viz", "APA/IEEE/BibTeX citations"],
                    ["core.research"]),
    28: VersionInfo(28, "Quantum & Edge", "Statevector Sim + Optimization",
                    ["Bell/GHZ/Hadamard quantum simulator", "QUBO simulated annealing", "Edge profile helper"],
                    ["core.quantum"]),
    29: VersionInfo(29, "Interplanetary", "DTN Comms + Orbital Nav + ECLSS",
                    ["Delay-tolerant networking queue", "Hohmann transfer delta-v", "Life support monitor"],
                    ["core.space"]),
    30: VersionInfo(30, "Singularity", "AGI Planner + Global Workspace + Ethics",
                    ["Recursive goal planner", "Global workspace simulation", "Alignment guardrail evaluator"],
                    ["core.singularity"]),
}


def get_version() -> str:
    """Return current semantic version string."""
    return CURRENT_VERSION


def get_version_info(major: int) -> Optional[VersionInfo]:
    """Return metadata for a specific major version (18-30)."""
    return VERSION_HISTORY.get(major)


def list_versions() -> List[VersionInfo]:
    """Return ordered list of all versions from v18 to v30."""
    return [VERSION_HISTORY[k] for k in sorted(VERSION_HISTORY)]


def check_migration_path(from_major: int, to_major: int = 30) -> List[str]:
    """Return ordered migration step descriptions between versions."""
    if from_major >= to_major:
        return []
    steps: List[str] = []
    for v in range(max(18, from_major) + 1, min(30, to_major) + 1):
        info = VERSION_HISTORY.get(v)
        if info:
            steps.append(f"v{v-1} → v{v} ({info.codename}): {info.title}")
    return steps

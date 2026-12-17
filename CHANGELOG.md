# Changelog — AgentDeep (current release v1.4.0; module roadmap v18 → v30)

All versions preserve backward compatibility with `agentdeep_v18` (`kit.py`, `core/approval.py`, `core/brief.py`, `core/auto_continue.py`, `core/providers/scraper.py`, `core/providers/openai_api.py`).

## v1.4.0
- Added provider-native tool response parsers, an LSP JSON-RPC client, hooks, and a `SKILL.md` loader.
- Added hardening tests and documented the v1.4.0 upgrade.

## v1.3.0
- Added the unified `AutonomyEngine` and provider-native tool schema builders for OpenAI, Anthropic, and Gemini.
- Wired `/rules`, `/map`, `/test`, `/checkpoint`, `/diff`, `/undo`, and `/loop <task>` into the CLI.

## v1.2.0
- Added project rules loading for `DEEPSEEK.md`, `AGENTS.md`, and `CLAUDE.md`.
- Added an AST-based repository map, structured unittest runner, and non-destructive Git checkpoints.

## v1.1.0
- Added an agentic tool-calling loop with approval gating and built-in tools.
- Added safe unified-diff editing with dry-run previews and undo support.
- Added an asynchronous MCP stdio client using JSON-RPC 2.0.

## v1.0.0
- Established the official release version and fixed Python 3.9 annotations and Windows SQLite connection cleanup.

## v30.0.0 — Singularity
- Added `core/singularity/` (`agi.py`, `consciousness.py`, `transhumanism.py`) with bounded recursive goal planning, Global Workspace simulation, and alignment safety guardrails.

## v29.0.0 — Interplanetary
- Added `core/space/` (`communication.py`, `navigation.py`, `life_support.py`) with light-time delay, DTN bundle queue, Hohmann transfer delta-v calculator, and ECLSS telemetry alerts.

## v28.0.0 — Quantum & Edge
- Added `core/quantum/` (`simulation.py`, `algorithms.py`, `optimization.py`) with single-qubit Hadamard statevector transform, Bell-state probabilities, and 1D simulated annealing.

## v27.0.0 — Research & Analysis
- Added `core/research/` (`search.py`, `analysis.py`, `visualization.py`, `citation.py`) with arXiv query URL builder, descriptive statistics, Pearson correlation, and APA/IEEE/BibTeX formatters.

## v26.0.0 — Creative Tools
- Added `core/creative/` (`design.py`, `media.py`, `content.py`, `visualization.py`) with CSS token extraction, media job specs, release note templates, and ASCII bar charts.

## v25.0.0 — Autonomous Development
- Added `core/autonomous/` (`self_healing.py`, `optimizer.py`, `nlp_coder.py`).

## v24.0.0 — Enterprise
- Added `enterprise/` (`auth.py`, `rbac.py`, `audit.py`, `compliance.py`, `deployment.py`) with PBKDF2 hashing, HMAC tokens, RBAC, append-only audit logs, GDPR/SOC2/HIPAA checks, and K8s manifests.

## v23.0.0 — Web & Cloud
- Added `web/` (`api.py`, `app.py`, `websocket.py`) with framework-agnostic REST route definitions, HTML dashboard renderer, and pub/sub hub.

## v22.0.0 — Plugin Ecosystem
- Added `core/plugins/` (`loader.py`, `manager.py`, `sandbox.py`, `marketplace.py`, `mcp.py`).

## v21.0.0 — Memory & Knowledge
- Added `core/memory/` (`short_term.py`, `long_term.py`, `vector.py`, `knowledge_graph.py`, `rag.py`) using pure Python and SQLite.

## v20.0.0 — Multi-Agent System
- Added `core/agents/` (`base.py`, `orchestrator.py`, `coder.py`, `reviewer.py`, `tester.py`, `documenter.py`, `architect.py`).

## v19.0.0 — Code Intelligence
- Added `core/intelligence/` (`lsp_client.py`, `ast_parser.py`, `refactor.py`, `metrics.py`, `security.py`, `completion.py`).

## v18.0.0 — Foundation
- Preserved original `kit.py` interactive Termux agent and expanded `core/i18n.py` from 4 to 20 languages.
- Added `core/version.py`, `core/platform.py`, `core/config.py`, `core/logger.py`, `core/session/`, `core/tools/`, and provider adapters (`anthropic.py`, `gemini.py`, `local.py`, `router.py`).

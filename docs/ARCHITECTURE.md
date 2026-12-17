# AgentDeep v18 → v30 Architecture

- `core/` — v18 core (i18n 20 languages, version, platform, config, logger, providers, approval, brief, auto_continue, session, tools)
- `core/intelligence/` — v19 LSP, AST, refactor, metrics, SAST, completion
- `core/agents/` — v20 orchestrator + specialized roles
- `core/memory/` — v21 short-term, long-term SQLite, pure-Python vector store, knowledge graph, RAG
- `core/plugins/` — v22 plugin loader, manager, restricted sandbox, marketplace, MCP router
- `web/` — v23 REST route definitions, dashboard HTML, WebSocket pub/sub hub
- `enterprise/` — v24 auth (PBKDF2/HMAC), RBAC, append-only audit, compliance checks, K8s manifest
- `core/autonomous/` — v25 self-healing diagnostics, optimizer hints, NLP planner
- `core/creative/` — v26 design token extraction, media spec, release notes, ASCII viz
- `core/research/` — v27 arXiv URL builder, descriptive stats, Pearson correlation, citations
- `core/quantum/` — v28 Hadamard transform, Bell probabilities, simulated annealing
- `core/space/` — v29 light-time delay, DTN queue, Hohmann delta-v, ECLSS monitor
- `core/singularity/` — v30 recursive goal planner, Global Workspace sim, alignment guardrails

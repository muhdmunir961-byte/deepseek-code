# Architecture

The current product release is **AgentDeep v1.4.0**. Product release numbers are separate from the internal capability-generation catalogue (`v18`–`v30`); the latter is for compatibility and module grouping, not a second release history.

## Application

- `kit.py` starts the interactive assistant and dispatches slash commands.
- `cli.py` provides current-version, platform, language, and optional capability-catalogue output.
- `core/providers/` adapts DeepSeek Web, OpenAI-compatible APIs, Anthropic, Gemini, and Ollama.
- `core/agent_loop.py` runs approval-gated tool calls; `core/autonomy_engine.py` connects project rules, repository maps, edits, tests, and Git checkpoints.
- `core/session/` stores conversations in SQLite and supports searching and exporting them.
- `core/i18n.py`, `core/config.py`, `core/platform.py`, and `core/logger.py` provide shared runtime services.

## Code and extension modules

- `core/intelligence/` contains AST, LSP, refactoring, metrics, security, and completion helpers. `lsp_jsonrpc.py` provides an async stdio transport for an externally installed language server.
- `core/tool_schemas.py` builds provider tool schemas; `core/tool_response_parser.py` converts native provider responses into the agent's tool-call representation.
- `core/hooks.py` provides a generic lifecycle callback registry. The host must register callbacks and emit events.
- `core/skills_loader.py` discovers `SKILL.md` files, by default under `skills/`. The repository ships no sample skill files.
- `core/agents/`, `core/memory/`, and `core/plugins/` provide specialized roles, memory/RAG helpers, plugin management, and MCP support.

## Supporting packages

- `enterprise/` contains authentication, RBAC, audit, compliance, and deployment helpers.
- `web/` contains framework-agnostic API routes, dashboard rendering, and WebSocket helpers.
- `core/autonomous/`, `core/creative/`, `core/research/`, `core/quantum/`, `core/space/`, and `core/singularity/` provide focused pure-Python utilities and simulations.
- `tests/` exercises the application modules; CI runs compilation and unittest checks on Linux, macOS, and Windows.

These packages expose Python APIs; their presence does not mean every helper is automatically activated by the interactive CLI.

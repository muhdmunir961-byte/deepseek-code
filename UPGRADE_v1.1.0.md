# DeepSeek Code v1.1.0 Upgrade Patch

Target repository: `https://github.com/muhdmunir961-byte/deepseek-code`

## Included Files
- `core/tools/diff_edit.py` — Unified diff preview (`dry_run`), safe write/replace, and in-memory `/undo` stack.
- `core/agent_loop.py` — Autonomous multi-step `<tool_call>{...}</tool_call>` loop with approval gating and built-in `read`, `write`, `edit`, `undo`, `glob`, and `grep` tools.
- `core/plugins/mcp_stdio.py` — Async JSON-RPC 2.0 MCP client over `stdio` subprocess transport.
- `tests/test_v110_agentic.py` — Unit tests covering all three modules (Python 3.9–3.12, Windows/Linux/macOS/Termux compatible).

## Steps for AI Agent to Apply
1. Copy `core/` and `tests/` from this archive directly into the repository root (do not delete existing files).
2. Update version metadata from `1.0.0` to `1.1.0` in `core/version.py`, `pyproject.toml`, `setup.py` (if present), and `CHANGELOG.md`.
3. Optionally wire `/loop` and `/undo` slash commands in `kit.py` using `core.agent_loop.AgentLoop` and `core.tools.diff_edit.DiffEditor`, and `/mcp` using `core.plugins.mcp_stdio.MCPStdioClient`.
4. Run verification:
   ```bash
   python3 -m compileall -q .
   python3 -m unittest discover -s tests -v
   ```
5. Commit with `feat: v1.1.0 — agentic tool-calling loop, diff editor, and MCP stdio client`, push to `origin/main`, and create annotated tag `v1.1.0`.

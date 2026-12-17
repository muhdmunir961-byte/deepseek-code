# DeepSeek Code v1.4.0 Upgrade Patch

Target repository: `https://github.com/muhdmunir961-byte/deepseek-code`

## Included Files
- `core/tool_response_parser.py` — Native JSON tool-call response parser for OpenAI, Anthropic, and Google Gemini (plus `<tool_call>` fallback).
- `core/intelligence/lsp_jsonrpc.py` — Async `Content-Length` framed JSON-RPC 2.0 LSP client over stdio (`pylsp`, `pyright`, `typescript-language-server`).
- `core/hooks.py` — Lifecycle `HookManager` (`pre_tool`, `post_edit`, `on_error`).
- `core/skills_loader.py` — Dynamic `SKILL.md` frontmatter discovery and loader.
- `tests/test_v140_hardening.py` — Tests for all 4 modules including a live framed LSP subprocess round-trip.

## Steps for AI Agent to Apply
1. Extract `core/` and `tests/` into the repository root without deleting existing files.
2. Delete `deepseek_code_v1.4.0_patch.zip`.
3. Replace the 3 remaining bare `except:` clauses in legacy files (`core/approval.py`, `core/providers/openai_api.py`, `core/providers/scraper.py`) with `except Exception:`.
4. Update version metadata to `1.4.0` in `core/version.py`, `pyproject.toml`, `setup.py` (if present), `CHANGELOG.md`, and `tests/test_agentdeep.py`.
5. Run verification:
   ```bash
   python3 -m compileall -q .
   python3 -m unittest discover -s tests -v
   ```
6. Commit with `feat: v1.4.0 — native tool parsers, LSP JSON-RPC client, hooks, and SKILL.md loader`, push to `origin/main`, and create annotated tag `v1.4.0`.

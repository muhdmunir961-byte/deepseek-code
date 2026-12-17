# DeepSeek Code v1.3.0 Upgrade Patch

Target repository: `https://github.com/muhdmunir961-byte/deepseek-code`

## Included Files
- `core/tool_schemas.py` — Native function/tool-calling schema builders for OpenAI, Anthropic, and Google Gemini.
- `core/autonomy_engine.py` — Unified `AutonomyEngine` connecting `DEEPSEEK.md`/`AGENTS.md`/`CLAUDE.md` rules, AST Repo Map, `AgentLoop`, `DiffEditor` (`/undo`), `run_tests`, `checkpoint`, and `diff_stat`.
- `tests/test_v130_engine.py` — End-to-end autonomous edit → test → pass loop tests, schema tests, and provider missing-key safeguard tests.

## Steps for AI Agent to Apply
1. Extract `core/` and `tests/` into the repository root without deleting existing files.
2. Delete `deepseek_code_v1.3.0_patch.zip`.
3. Wire slash commands in `kit.py`: `/rules` (`load_project_rules`), `/map` (`build_repo_map`), `/test` (`run_unittest_suite`), `/checkpoint` (`create_checkpoint`), `/diff` (`diff_stat`), and `/loop <task>` (`AutonomyEngine`).
4. Update version metadata to `1.3.0` in `core/version.py`, `pyproject.toml`, `setup.py` (if present), `CHANGELOG.md`, and `tests/test_agentdeep.py`.
5. Run verification:
   ```bash
   python3 -m compileall -q .
   python3 -m unittest discover -s tests -v
   ```
6. Commit with `feat: v1.3.0 — unified AutonomyEngine and native tool schemas`, push to `origin/main`, and create annotated tag `v1.3.0`.

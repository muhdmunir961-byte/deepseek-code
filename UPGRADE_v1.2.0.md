# DeepSeek Code v1.2.0 Upgrade Patch

Target repository: `https://github.com/muhdmunir961-byte/deepseek-code`

## Included Files
- `core/project_rules.py` — Discovers and merges `DEEPSEEK.md`, `AGENTS.md`, and `CLAUDE.md` project instructions from `cwd` up to `.git`.
- `core/intelligence/repo_map.py` — Compact AST repository map generator skipping `.git`, `__pycache__`, `node_modules`, and virtual environments.
- `core/tools/test_runner.py` — Structured `unittest` runner returning pass/fail counts and failing test names for autonomous test-fix loops.
- `core/tools/git_checkpoint.py` — Safe `git diff --stat` and non-destructive stash checkpoint helper.
- `tests/test_v120_pro.py` — Unit tests covering all 4 modules (Python 3.9–3.12, Windows/Linux/macOS/Termux compatible).

## Steps for AI Agent to Apply
1. Extract `core/` and `tests/` into the repository root without deleting existing files.
2. Delete `deepseek_code_v1.2.0_patch.zip`.
3. Update version metadata to `1.2.0` in `core/version.py`, `pyproject.toml`, `setup.py` (if present), `CHANGELOG.md`, and `tests/test_agentdeep.py`.
4. Run verification:
   ```bash
   python3 -m compileall -q .
   python3 -m unittest discover -s tests -v
   ```
5. Commit with `feat: v1.2.0 — project rules loader, AST repo map, test runner, and git checkpoints`, push to `origin/main`, and create annotated tag `v1.2.0`.

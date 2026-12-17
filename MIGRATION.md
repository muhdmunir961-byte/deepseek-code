# Migration Guide (v18 → v30)

1. **Backup your v18 config & sessions**: `~/.agentdeep_config.json` and `~/.agentdeep_sessions/`.
2. **Drop-in upgrade**: All original `kit.py`, `core/approval.py`, `core/brief.py`, `core/auto_continue.py`, and `core/providers/` files remain intact.
3. **Verify platform & version registry**:
   ```bash
   python3 cli.py --version
   python3 cli.py --platform
   python3 cli.py --migrate-from 18
   ```
4. **Run the verification test suite**:
   ```bash
   python3 -m unittest discover -s tests -v
   ```
5. **Optional integrations**: Install extra packages from `requirements.txt` only when connecting live providers (`rich`, `aiohttp`, `websockets`, `prompt_toolkit`).

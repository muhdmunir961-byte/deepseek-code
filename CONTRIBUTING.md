# Contributing to AgentDeep

1. Fork the repository and create a feature branch from `main`.
2. Keep Python 3.8+ and Termux compatibility intact.
3. Add or update unit tests in `tests/`.
4. Verify before opening a Pull Request:
   ```bash
   python3 -m compileall -q .
   python3 -m unittest discover -s tests -v
   ```
5. Never commit API keys, `.env`, `~/.agentdeep_config.json`, or session databases.

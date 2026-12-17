# Security Policy

## Supported Versions

| Version | Supported |
| --- | --- |
| 30.x | Yes |
| 29.x | Yes |
| 28.x | Yes |
| < 28.0 | No |

## Reporting a Vulnerability

Do not open public issues for security vulnerabilities. Report privately via GitHub Security Advisories or email the repository maintainers.

## Known Hardening Notes
- `core/tools/shell.py` uses `shell=True` for interactive CLI commands — always keep human-in-the-loop approval enabled (`core/approval.py`).
- Never hardcode API keys in code; use environment variables (`DEEPSEEK_API_KEY`, `AGENTDEEP_API_KEY`) or `~/.agentdeep_config.json` (excluded in `.gitignore`).

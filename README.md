# AgentDeep v18 → v30

Modular Python AI Coding Agent built directly on top of your uploaded `agentdeep_v18` codebase, expanded cleanly from **v18 (Foundation)** through **v30 (Singularity)** with **20 languages**, cross-platform detection (Termux, Linux, macOS, Windows/WSL, Docker/K8s, Cloud), and zero-dependency core tests.

## Quick Start

```bash
# Inspect version, platform, and full v18 → v30 roadmap (stdlib only)
python3 cli.py --versions
python3 cli.py --platform
python3 cli.py --migrate-from 18

# Run all unit tests
python3 -m unittest discover -s tests -v

# Run interactive Termux CLI (requires optional rich/prompt_toolkit/aiohttp/websockets)
pip install -r requirements.txt
python3 kit.py
```

## Notes on Optional / Simulated Modules
Modules from **v19–v30** provide clean, runnable pure-Python implementations and local simulators so the entire package works offline on Termux and standard Python 3.8+ without crashing on missing heavy SDKs (such as `qiskit`, `chromadb`, `neo4j`, or `fastapi`). Plug live API endpoints/SDKs into the provider and adapter classes when deploying to production.

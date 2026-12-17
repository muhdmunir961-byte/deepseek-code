
<div align="center">

<img width="339" height="440" alt="DeepSeek Code" src="https://github.com/user-attachments/assets/431b82f0-0a8a-498e-9975-0b606d2b5bf2" />

<h1>DeepSeek Code v1.0.0</h1>

<p><strong>Cross-Platform AI Coding Agent for Termux, Linux, macOS, and Windows</strong></p>

<p>
  <a href="https://github.com/muhdmunir961-byte/deepseek-code/releases"><img src="https://img.shields.io/badge/version-v1.0.0-38bdf8?style=flat-square" alt="Version" /></a>
  <a href="https://github.com/muhdmunir961-byte/deepseek-code/actions/workflows/ci.yml"><img src="https://github.com/muhdmunir961-byte/deepseek-code/actions/workflows/ci.yml/badge.svg?style=flat-square" alt="CI Status" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-22c55e?style=flat-square" alt="License" /></a>
  <img src="https://img.shields.io/badge/python-3.9%2B-3b82f6?style=flat-square" alt="Python 3.9+" />
  <img src="https://img.shields.io/badge/languages-20%20i18n-a855f7?style=flat-square" alt="20 Languages" />
</p>

<p>
  <a href="#quick-start">Quick Start</a> •
  <a href="#features">Features</a> •
  <a href="#commands">Commands</a> •
  <a href="#supported-providers">Providers</a> •
  <a href="#architecture">Architecture</a> •
  <a href="#documentation">Docs</a>
</p>

</div>

                              **Cross-Platform AI Coding Agent for Termux, Linux, macOS, and Windows**

            [Version](https://www.google.com/search?q=https%3A%2F%2Fgithub.com%2Fmuhdmunir961-byte%2Fdeepseek-code%2Freleases)
      [CI Status](https://www.google.com/search?q=https%3A%2F%2Fgithub.com%2Fmuhdmunir961-byte%2Fdeepseek-code%2Factions%2Fworkflows%2Fci.yml)
                                         [License](https://www.google.com/search?q=LICENSE)




[Quick Start](#quick-start) • [Features](#features) • [Commands](#commands) • [Providers](#supported-providers) • [Architecture](#architecture) • [Docs](#documentation)

---

## Features

- **Multi-Provider Streaming** — DeepSeek Web scraping, OpenAI-compatible APIs, Anthropic (Claude), Google Gemini, and local LLMs via Ollama (`aiohttp` async SSE/NDJSON with retries and timeouts).
- **20 Languages (900 translations)** — `ms`, `en`, `id`, `es`, `zh`, `ar`, `ja`, `ko`, `pt`, `fr`, `de`, `ru`, `hi`, `th`, `vi`, `it`, `tr`, `nl`, `pl`, `sv`.
- **SQLite Session Persistence** — Save, search, list, and export conversations as `JSON`, `Markdown`, or `HTML`.
- **Code Intelligence** — Python AST parsing, LSP diagnostics, refactoring helpers, cyclomatic complexity metrics, and SAST security scanning.
- **Multi-Agent Orchestration** — Built-in `architect`, `coder`, `reviewer`, `tester`, and `documenter` roles.
- **Memory & RAG** — Short-term sliding window memory, persistent SQLite long-term memory, pure-Python cosine vector store, knowledge graph, and RAG prompt builder.
- **Plugins & MCP** — Dynamic plugin manager, marketplace catalog, restricted expression sandbox, and JSON-RPC 2.0 MCP router.
- **Enterprise Utilities** — PBKDF2-HMAC-SHA256 hashing, HMAC-signed tokens, RBAC policy checks, append-only JSONL audit logging, and compliance checklist evaluators.
- **Cross-Platform Detection** — Automatic detection for Termux, WSL, Linux distros, macOS, Windows, Docker, Kubernetes, and cloud providers.

## Quick Start

### Termux (Android)

```bash
pkg update && pkg upgrade -y
pkg install python python-pip git -y
# Optional: required for DeepSeek Web scraping mode only
pkg install chromium -y

git clone https://github.com/muhdmunir961-byte/deepseek-code.git
cd deepseek-code
pip install -r requirements.txt
python3 kit.py
```

### Linux (Ubuntu / Debian / Fedora / Arch)

```bash
git clone https://github.com/muhdmunir961-byte/deepseek-code.git
cd deepseek-code
python3 -m pip install -r requirements.txt
python3 kit.py
```

### macOS (Intel & Apple Silicon)

```bash
git clone https://github.com/muhdmunir961-byte/deepseek-code.git
cd deepseek-code
python3 -m pip install -r requirements.txt
python3 kit.py
```

### Windows (PowerShell / CMD)

```powershell
git clone https://github.com/muhdmunir961-byte/deepseek-code.git
cd deepseek-code
py -m pip install -r requirements.txt
py kit.py
```

> On **Windows (WSL)**, use the Linux commands (`python3`).

### Docker

```bash
docker compose up --build
```

### Zero-Dependency Commands (Stdlib Only)

```bash
python3 cli.py --version
python3 cli.py --platform
python3 cli.py --versions
python3 -m unittest discover -s tests -v
```

> On Windows without `python3`, replace `python3` with `py`.

## Commands

| Command | Description |
| :--- | :--- |
| `/mode <scrape\|api\|anthropic\|gemini\|local>` | Switch active provider mode |
| `/session [list\|new\|export]` | Manage SQLite chat sessions |
| `/agent <role> <task>` | Dispatch a multi-agent task |
| `/memory [list\|save\|recall\|search]` | Manage long-term memory & vector search |
| `/plugin [list\|market]` | View plugins & marketplace catalog |
| `/intelligence <file.py>` | Run diagnostics, AST symbols, metrics & SAST |
| `/enterprise [status\|role\|audit]` | Check RBAC role and audit log |
| `/platform` | Show detected runtime platform |
| `/version` | Show current version & roadmap |
| `/help` | List all available commands |

## Supported Providers

| Provider | Mode | Default Model | Env Variable |
| :--- | :--- | :--- | :--- |
| DeepSeek Web | `scrape` | `deepseek-chat` | — (free web session) |
| DeepSeek / OpenAI-compatible | `api` | `deepseek-chat` | `DEEPSEEK_API_KEY` / `AGENTDEEP_API_KEY` |
| Anthropic (Claude) | `anthropic` | `claude-3-sonnet-20240229` | `AGENTDEEP_API_KEY` |
| Google Gemini | `gemini` | `gemini-2.5-flash` | `AGENTDEEP_API_KEY` |
| Ollama (Local) | `local` | `codellama` | — (`http://localhost:11434`) |

## Architecture

```text
deepseek-code/
├── kit.py                 # Interactive CLI (all subsystems wired)
├── cli.py                 # Zero-dependency inspection CLI
├── core/
│   ├── i18n.py            # 20 languages x 45 keys (900 translations)
│   ├── version.py         # Version & roadmap registry
│   ├── platform.py        # Termux / Linux / macOS / Windows / Cloud detection
│   ├── providers/         # DeepSeek, OpenAI, Anthropic, Gemini, Ollama, Router
│   ├── session/           # SQLite persistence, search, export
│   ├── intelligence/      # LSP, AST, refactor, metrics, SAST, completion
│   ├── agents/            # Orchestrator + specialized agent roles
│   ├── memory/            # Short/long-term, vector store, knowledge graph, RAG
│   ├── plugins/           # Loader, manager, sandbox, marketplace, MCP
│   └── tools/             # Filesystem, shell, git, search, docker, k8s, db
├── web/                   # Dashboard HTML, REST route definitions, WebSocket hub
├── enterprise/            # Auth (PBKDF2/HMAC), RBAC, audit, compliance, K8s
├── tests/                 # Unit test suite
└── docs/                  # Architecture docs
```

## Optional / Simulated Modules

    Extension packages (`core/autonomous`, `core/creative`, `core/research`, `core/quantum`, `core/space`, `core/singularity`) ship as lightweight pure-Python implementations and local simulators so everything runs offline on Termux and standard Python 3.9+ without crashing on heavy optional SDKs (`qiskit`, `chromadb`, `neo4j`, or `fastapi`).

## Documentation

- [Architecture Overview](https://www.google.com/search?q=docs%2FARCHITECTURE.md)
- [Audit Report](https://www.google.com/search?q=AUDIT_REPORT.md)
- [Security Policy](SECURITY.md)
- [Contributing Guide](CONTRIBUTING.md)
- [Changelog](CHANGELOG.md)

## License

[MIT License](https://www.google.com/search?q=LICENSE)

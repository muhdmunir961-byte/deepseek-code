# DeepSeek Code

<p align="center">
  <img width="339" height="440" alt="DeepSeek Code terminal interface" src="https://github.com/user-attachments/assets/9b30962b-08cd-468e-9bb1-edd354fd0760" />
  <br />
  <strong>A cross-platform AI coding assistant for Termux, Linux, macOS, and Windows.</strong>
</p>

![Release](https://img.shields.io/badge/release-v1.4.0-0ea5e9?style=flat-square)
![Python](https://img.shields.io/badge/python-3.8%2B-3776ab?style=flat-square)
[![CI](https://github.com/muhdmunir961-byte/deepseek-code/actions/workflows/ci.yml/badge.svg)](https://github.com/muhdmunir961-byte/deepseek-code/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-22c55e?style=flat-square)](LICENSE)

The current product release is **v1.4.0**. The internal capability catalogue also uses generation labels (`v18`–`v30`); those labels describe module groups, not product releases. They are hidden from the normal startup and version output.

## What it does

- **Chat with your preferred provider:** DeepSeek Web, OpenAI-compatible APIs, Anthropic, Google Gemini, or a local Ollama server.
- **Work with code:** project rules, repository maps, AST and LSP diagnostics, refactoring helpers, metrics, and security scanning.
- **Use agent workflows:** multi-agent roles, approval-gated tools, autonomous edit/test loops, Git checkpoints, and undo for the latest autonomous edit.
- **Keep work available:** persistent SQLite sessions, search/export, memory and retrieval utilities, plugins, and MCP support.
- **Extend the app:** provider-native tool-response parsers, a stdio LSP JSON-RPC client, lifecycle hooks, and a `SKILL.md` discovery/loader API.
- **Use the interface in 20 languages.**

The v1.4 extension APIs are building blocks: for example, the LSP client requires a language-server command, hooks run when the host registers and emits them, and no sample `SKILL.md` files ship in `skills/` by default.

## Install and run

### Linux, macOS, and Termux

```bash
git clone https://github.com/muhdmunir961-byte/deepseek-code.git
cd deepseek-code
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
agentdeep
```

### Windows (PowerShell)

```powershell
git clone https://github.com/muhdmunir961-byte/deepseek-code.git
cd deepseek-code
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install .
agentdeep
```

To run directly from a source checkout instead of installing the package, install `requirements.txt` and start `python3 kit.py` (Windows: `py kit.py`). DeepSeek Web scraping mode may additionally require Chromium; API and local provider modes do not.

The package metadata declares Python **3.8+**. CI currently exercises Python 3.9–3.12.

## Interactive commands

Start the app with `agentdeep` or `python3 kit.py`, then use:

| Command | Purpose |
| --- | --- |
| `/mode <scrape\|api\|anthropic\|gemini\|local>` | Select a provider |
| `/session [list\|new\|export]` | Manage saved conversations |
| `/agent <role> <task>` | Run a task with a specialized agent |
| `/memory [list\|save\|recall\|search]` | Manage stored memory |
| `/plugin [list\|market]` | List plugins or browse the catalog |
| `/intelligence <file.py>` | Inspect a Python file |
| `/rules` and `/map` | Read project rules and build a repository map |
| `/test` | Run the repository's unittest suite |
| `/checkpoint [label]`, `/diff`, `/undo` | Checkpoint, inspect changes, or undo the latest autonomous edit |
| `/loop <task>` | Run an autonomous coding workflow |
| `/version`, `/platform`, `/help` | Show the current release, platform, or help |

Use `/help` in the app for the full command list.

## Provider modes

| Mode | Provider |
| --- | --- |
| `scrape` | DeepSeek Web session |
| `api` | DeepSeek and other OpenAI-compatible APIs |
| `anthropic` | Anthropic Messages API |
| `gemini` | Google Gemini API |
| `local` | Ollama-compatible local server |

Configure credentials and provider settings in the app configuration. Never commit API keys or local configuration files.

## Command-line utilities

```bash
python3 cli.py --version      # Print the current product release
python3 cli.py --platform     # Print detected platform details
python3 cli.py --versions     # Explicitly list internal capability generations
python3 cli.py --lang ms      # Select the display language
```

`--versions` is an internal architecture catalogue, not a list of historical product releases. The ordinary CLI output and `/version` show only the current product release.

## Development

```bash
python3 -m pip install -r requirements.txt
python3 -m compileall -q .
python3 -m unittest discover -s tests -v
```

## Project layout

```text
kit.py                         Interactive assistant
cli.py                         Version and platform utilities
core/providers/                Provider adapters
core/agent_loop.py             Approval-gated tool loop
core/autonomy_engine.py        Rules, planning, edits, tests, and checkpoints
core/intelligence/             AST/LSP tools and code analysis
core/tool_response_parser.py   Native provider tool-call parsers
core/intelligence/lsp_jsonrpc.py  Async stdio LSP transport
core/hooks.py                  Lifecycle hook manager
core/skills_loader.py          SKILL.md discovery and loading
core/agents/                   Specialized agent roles
core/memory/                   Session memory, vectors, graph, and RAG
core/plugins/                  Plugins and MCP support
enterprise/                    Auth, RBAC, audit, and compliance helpers
web/                           Dashboard and API helpers
skills/                        Optional user-provided SKILL.md files
tests/                         Unit tests
```

For details, see the [architecture guide](docs/ARCHITECTURE.md), [upgrade guide](MIGRATION.md), [release notes](CHANGELOG.md), [security policy](SECURITY.md), and [contributing guide](CONTRIBUTING.md).

## License

[MIT](LICENSE)

#!/usr/bin/env python3
"""config.py — Persistent JSON configuration with environment overrides."""

import json
import os
from dataclasses import dataclass, asdict, field
from pathlib import Path
from typing import Dict, Any, Optional

DEFAULT_CONFIG_PATH = Path.home() / ".agentdeep_config.json"


@dataclass
class AgentDeepConfig:
    lang: str = "ms"
    mode: str = "scrape"
    model: str = "deepseek-chat"
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    max_auto_continue: int = 5
    log_level: str = "INFO"
    sessions_dir: str = str(Path.home() / ".agentdeep_sessions")
    plugins_dir: str = "plugins"
    enable_sandbox: bool = True
    extra: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class ConfigManager:
    """Load, update, and persist AgentDeep configuration safely."""

    def __init__(self, path: Optional[Path] = None):
        self.path = Path(path) if path else DEFAULT_CONFIG_PATH
        self.config = self.load()

    def load(self) -> AgentDeepConfig:
        data: Dict[str, Any] = {}
        if self.path.exists():
            try:
                loaded = json.loads(self.path.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    data = loaded
            except (OSError, json.JSONDecodeError):
                data = {}
        cfg = AgentDeepConfig(
            lang=os.environ.get("AGENTDEEP_LANG", data.get("lang", "ms")),
            mode=os.environ.get("AGENTDEEP_MODE", data.get("mode", "scrape")),
            model=os.environ.get("AGENTDEEP_MODEL", data.get("model", "deepseek-chat")),
            api_key=os.environ.get("AGENTDEEP_API_KEY", data.get("api_key")),
            base_url=os.environ.get("AGENTDEEP_BASE_URL", data.get("base_url")),
            max_auto_continue=int(data.get("max_auto_continue", 5)),
            log_level=os.environ.get("AGENTDEEP_LOG_LEVEL", data.get("log_level", "INFO")),
            sessions_dir=data.get("sessions_dir", str(Path.home() / ".agentdeep_sessions")),
            plugins_dir=data.get("plugins_dir", "plugins"),
            enable_sandbox=bool(data.get("enable_sandbox", True)),
            extra=data.get("extra", {}) if isinstance(data.get("extra"), dict) else {},
        )
        return cfg

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.config.to_dict(), indent=2), encoding="utf-8")

    def get(self, key: str, default: Any = None) -> Any:
        return getattr(self.config, key, self.config.extra.get(key, default))

    def set(self, key: str, value: Any) -> None:
        if hasattr(self.config, key):
            setattr(self.config, key, value)
        else:
            self.config.extra[key] = value

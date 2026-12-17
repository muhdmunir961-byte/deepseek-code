"""Core components for AgentDeep."""
from .version import CURRENT_VERSION, get_version, list_versions
from .platform import detect_platform
from .i18n import LANGS, t, set_language, get_lang

__version__ = CURRENT_VERSION
__all__ = ["CURRENT_VERSION", "get_version", "list_versions", "detect_platform", "LANGS", "t", "set_language", "get_lang"]

"""Providers package with graceful optional dependency loading."""

from .base import BaseProvider, ProviderConfig, StreamChunk
from .anthropic import AnthropicProvider
from .gemini import GeminiProvider
from .local import LocalOllamaProvider
from .router import ProviderRouter

try:
    from .scraper import DeepSeekScraper
except ImportError:
    DeepSeekScraper = None  # type: ignore

try:
    from .openai_api import OpenAIProvider
except ImportError:
    OpenAIProvider = None  # type: ignore

__all__ = [
    "BaseProvider",
    "ProviderConfig",
    "StreamChunk",
    "AnthropicProvider",
    "GeminiProvider",
    "LocalOllamaProvider",
    "ProviderRouter",
    "DeepSeekScraper",
    "OpenAIProvider",
]

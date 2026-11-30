import logging
from collections.abc import AsyncIterator, Sequence
from langchain_core.messages import BaseMessage
from langchain_ollama import ChatOllama
from langchain_groq import ChatGroq
from app.core.config import Settings
from app.llm.base import BaseLLMProvider, LLMProviderError

logger = logging.getLogger(__name__)


class OllamaProvider(BaseLLMProvider):
    name = "ollama"
    def __init__(self, settings: Settings):
        self.settings = settings
        self.model = settings.ollama_model

    async def astream(self, messages: Sequence[BaseMessage], model: str | None = None) -> AsyncIterator[str]:
        try:
            llm = ChatOllama(base_url=self.settings.ollama_base_url, model=model or self.model, temperature=0)
            async for chunk in llm.astream(list(messages)):
                if chunk.content:
                    yield str(chunk.content)
        except Exception as exc:
            raise LLMProviderError(self.name, str(exc), transient=True) from exc


class GroqProvider(BaseLLMProvider):
    name = "groq"
    def __init__(self, settings: Settings):
        self.settings = settings
        self.model = settings.groq_model

    async def astream(self, messages: Sequence[BaseMessage], model: str | None = None) -> AsyncIterator[str]:
        if not self.settings.groq_api_key:
            raise LLMProviderError(self.name, "GROQ_API_KEY is not configured")
        try:
            llm = ChatGroq(api_key=self.settings.groq_api_key, model=model or self.model, temperature=0)
            async for chunk in llm.astream(list(messages)):
                if chunk.content:
                    yield str(chunk.content)
        except Exception as exc:
            raise LLMProviderError(self.name, str(exc), transient=True) from exc


class LLMProviderManager:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.providers = {"ollama": OllamaProvider(settings), "groq": GroqProvider(settings)}

    def available(self) -> list[dict]:
        return [{"name": name, "model": provider.model, "configured": name == "ollama" or bool(self.settings.groq_api_key), "primary": name == self.settings.llm_primary} for name, provider in self.providers.items()]

    def select(self, requested: str | None) -> tuple[str, BaseLLMProvider]:
        name = requested or self.settings.llm_primary
        if name not in self.providers:
            raise LLMProviderError(name, f"Unknown provider: {name}")
        return name, self.providers[name]

    def fallback(self, current: str) -> tuple[str, BaseLLMProvider] | None:
        if not self.settings.llm_fallback_enabled:
            return None
        fallback = "groq" if current == "ollama" else "ollama"
        return fallback, self.providers[fallback]


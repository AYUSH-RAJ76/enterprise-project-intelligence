from abc import ABC, abstractmethod
from collections.abc import AsyncIterator, Sequence
from typing import Any
from langchain_core.messages import BaseMessage


class LLMProviderError(RuntimeError):
    def __init__(self, provider: str, message: str, transient: bool = False):
        super().__init__(message)
        self.provider, self.transient = provider, transient


class BaseLLMProvider(ABC):
    name: str
    model: str

    @abstractmethod
    async def astream(self, messages: Sequence[BaseMessage], model: str | None = None) -> AsyncIterator[str]:
        raise NotImplementedError

    async def ainvoke(self, messages: Sequence[BaseMessage], model: str | None = None) -> str:
        parts = [part async for part in self.astream(messages, model)]
        return "".join(parts)


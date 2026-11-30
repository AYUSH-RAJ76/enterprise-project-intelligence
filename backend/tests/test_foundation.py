import pytest
from langchain_core.messages import AIMessage
from app.agents.graph import ChatGraph
from app.llm.base import BaseLLMProvider, LLMProviderError
from app.llm.providers import LLMProviderManager
from app.core.config import Settings


class FakeProvider(BaseLLMProvider):
    name = "fake"
    model = "fake-model"
    def __init__(self, response: str = "mock response", fail: bool = False): self.response, self.fail = response, fail
    async def astream(self, messages, model=None):
        if self.fail: raise LLMProviderError(self.name, "temporary failure", transient=True)
        yield self.response


@pytest.mark.asyncio
async def test_langgraph_execution():
    manager = LLMProviderManager(Settings())
    manager.providers = {"ollama": FakeProvider("hello")}
    result = await ChatGraph(manager).invoke([], "hi", "ollama", None)
    assert result["response"] == "hello"


@pytest.mark.asyncio
async def test_automatic_fallback():
    settings = Settings(llm_fallback_enabled=True)
    manager = LLMProviderManager(settings)
    manager.providers["ollama"] = FakeProvider(fail=True)
    manager.providers["groq"] = FakeProvider("fallback")
    result = await ChatGraph(manager).invoke([], "hi", "ollama", None)
    assert result["response"] == "fallback"
    assert result["provider"] == "groq"


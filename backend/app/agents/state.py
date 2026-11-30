from typing import Any, TypedDict
from langchain_core.messages import BaseMessage

class Subtask(TypedDict):
    id: str
    question: str
    integration: str
    tool: str
    arguments: dict[str, Any]

class Evidence(TypedDict):
    evidence_id: str
    source: str
    external_record_id: str
    content: str
    title: str | None
    timestamp: str | None
    author: str | None
    source_url: str | None
    relevance_score: float
    metadata: dict[str, Any]

class AgentState(TypedDict, total=False):
    conversation_id: str | None
    user_id: str | None
    user_query: str
    message_history: list[BaseMessage]
    query_intent: str
    subtasks: list[Subtask]
    selected_integrations: list[str]
    retrieved_evidence: list[Evidence]
    retrieval_errors: list[str]
    memory_context: list[str]
    generated_answer: str
    citation_metadata: list[dict[str, Any]]
    active_provider: str | None
    model: str | None
    iteration: int
    max_iterations: int
    progress: list[dict[str, Any]]
    retrieval_mode: str
    memory_retrieved: bool
    verification_result: dict[str, Any]


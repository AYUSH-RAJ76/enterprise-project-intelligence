from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    user_id: str = "anonymous"
    conversation_id: str | None = None
    message: str = Field(min_length=1, max_length=20000)
    provider: Literal["ollama", "groq"] | None = None
    model: str | None = None


class MessageResponse(BaseModel):
    id: str
    role: str
    content: str
    provider: str | None = None
    model: str | None = None
    created_at: datetime


class ConversationResponse(BaseModel):
    id: str
    title: str
    created_at: datetime
    updated_at: datetime
    messages: list[MessageResponse] = []


class ProviderResponse(BaseModel):
    name: str
    model: str
    configured: bool
    primary: bool


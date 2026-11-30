from sqlalchemy import select
from sqlalchemy.orm import Session
from app.agents.graph import ChatGraph
from app.models.entities import Conversation, Message
from app.rag.retrieval import HybridRetriever
from app.rag.embeddings import BGEEmbedding, CachedEmbeddingService
from app.memory.service import MemoryService


class ChatService:
    def __init__(self, db: Session, graph: ChatGraph):
        self.db, self.graph = db, graph

    def get_or_create(self, conversation_id: str | None) -> Conversation:
        conversation = self.db.get(Conversation, conversation_id) if conversation_id else None
        if not conversation:
            conversation = Conversation()
            self.db.add(conversation); self.db.commit(); self.db.refresh(conversation)
        return conversation

    async def answer(self, conversation_id: str | None, text: str, provider: str | None, model: str | None, user_id: str = "anonymous"):
        conversation = self.get_or_create(conversation_id)
        history = [{"role": m.role, "content": m.content} for m in sorted(conversation.messages, key=lambda x: x.created_at)]
        user_message = Message(conversation_id=conversation.id, role="user", content=text)
        self.db.add(user_message); self.db.commit()
        memory = MemoryService(self.db)
        if text.lower().startswith("forget "):
            memory.forget(user_id, text[7:].strip())
        result = await self.graph.invoke(history, text, provider, model, conversation_id=conversation.id, indexed_retriever=HybridRetriever(self.db, CachedEmbeddingService(BGEEmbedding())), memory_service=memory, user_id=user_id)
        assistant = Message(conversation_id=conversation.id, role="assistant", content=result["response"], provider=result.get("provider"), model=model)
        self.db.add(assistant); self.db.commit(); self.db.refresh(assistant)
        memory.extract_and_persist(user_id, text, result.get("evidence", []))
        if conversation.title == "New conversation":
            conversation.title = text[:80]
            self.db.commit()
        return conversation, assistant, result


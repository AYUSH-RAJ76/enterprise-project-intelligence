import json
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.agents.graph import ChatGraph
from app.core.config import get_settings
from app.database.session import get_db
from app.llm.providers import LLMProviderManager
from app.models.entities import Conversation
from app.schemas.chat import ChatRequest, ConversationResponse, MessageResponse, ProviderResponse
from app.services.chat import ChatService
from app.api.integrations import registry as integration_registry

router = APIRouter(prefix="/api")
manager = LLMProviderManager(get_settings())
chat_graph = ChatGraph(manager, integration_registry)


def serialize(conversation: Conversation) -> dict:
    return {"id": conversation.id, "title": conversation.title, "created_at": conversation.created_at, "updated_at": conversation.updated_at,
            "messages": [{"id": m.id, "role": m.role, "content": m.content, "provider": m.provider, "model": m.model, "created_at": m.created_at} for m in conversation.messages]}


@router.get("/health")
def health(): return {"status": "ok"}


@router.get("/providers", response_model=list[ProviderResponse])
def providers(): return manager.available()


@router.get("/conversations", response_model=list[ConversationResponse])
def conversations(db: Session = Depends(get_db)):
    return [serialize(x) for x in db.scalars(select(Conversation).order_by(Conversation.updated_at.desc())).all()]


@router.get("/conversations/{conversation_id}", response_model=ConversationResponse)
def conversation(conversation_id: str, db: Session = Depends(get_db)):
    item = db.get(Conversation, conversation_id)
    if not item: raise HTTPException(404, "Conversation not found")
    return serialize(item)


@router.delete("/conversations/{conversation_id}")
def delete_conversation(conversation_id: str, db: Session = Depends(get_db)):
    item = db.get(Conversation, conversation_id)
    if not item: raise HTTPException(404, "Conversation not found")
    db.delete(item); db.commit(); return {"deleted": True}


@router.post("/chat")
async def chat(request: ChatRequest, db: Session = Depends(get_db)):
    async def events():
        try:
            conversation, assistant, result = await ChatService(db, chat_graph).answer(request.conversation_id, request.message, request.provider, request.model, request.user_id)
            for progress in result.get("progress", []):
                yield f"data: {json.dumps({'type': 'progress', **progress})}\n\n"
            for word in assistant.content.split(" "):
                yield f"data: {json.dumps({'type': 'token', 'content': word + ' '})}\n\n"
            yield f"data: {json.dumps({'type': 'done', 'conversation_id': conversation.id, 'message_id': assistant.id, 'provider': assistant.provider, 'model': assistant.model, 'citations': result.get('citations', []), 'intent': result.get('intent'), 'retrieval_mode': result.get('retrieval_mode'), 'evidence': result.get('evidence', [])})}\n\n"
        except Exception as exc:
            yield f"data: {json.dumps({'type': 'error', 'message': str(exc)})}\n\n"
    return StreamingResponse(events(), media_type="text/event-stream", headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.core.config import get_settings
from app.database.session import get_db
from app.integrations.registry import IntegrationRegistry
from app.rag.retrieval import HybridRetriever
from app.rag.embeddings import BGEEmbedding, CachedEmbeddingService
from app.rag.sync import SyncWorker

router = APIRouter(prefix="/api/rag")
registry = IntegrationRegistry(get_settings())
embeddings = CachedEmbeddingService(BGEEmbedding())

class SyncRequest(BaseModel): tool: str; arguments: dict = {}
class SearchRequest(BaseModel): query: str; top_k: int = 10

@router.post("/sync/{integration}")
async def sync(integration: str, request: SyncRequest, db: Session = Depends(get_db)):
    if integration not in registry.integrations: raise HTTPException(404, "Unknown integration")
    try: return await SyncWorker(db, integration, registry).run(request.tool, request.arguments)
    except Exception as exc: raise HTTPException(502, str(exc))

@router.post("/search")
def search(request: SearchRequest, db: Session = Depends(get_db)):
    return {"mode": "hybrid", "results": HybridRetriever(db, embeddings).hybrid(request.query, request.top_k)}

@router.get("/sync/status")
def sync_status(db: Session = Depends(get_db)):
    from app.models.rag import SynchronizationCheckpoint
    return [{"integration": x.integration, "last_successful_sync": x.last_successful_sync} for x in db.query(SynchronizationCheckpoint).all()]


from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import router
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.database.session import Base, engine
from app.models import entities, rag, memory  # noqa: F401
from app.api.integrations import router as integration_router
from app.api.rag import router as rag_router
from app.api.memory import router as memory_router
from app.core.observability import observability_middleware

configure_logging()
settings = get_settings()
Base.metadata.create_all(bind=engine)
app = FastAPI(title="Project Intelligence Chatbot", version="0.1.0")
app.state.settings = settings
app.middleware("http")(observability_middleware)
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.include_router(router)
app.include_router(integration_router)
app.include_router(rag_router)
app.include_router(memory_router)


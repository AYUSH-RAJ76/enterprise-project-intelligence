# API documentation

Core: `GET /api/health`, `GET /api/providers`, `POST /api/chat`, conversation CRUD.

Integrations: `GET /api/integrations/status`, `GET /api/integrations/tools`, `POST /api/integrations/tools/{name}`, integration health and Gmail OAuth endpoints.

RAG: `POST /api/rag/search`, `POST /api/rag/sync/{integration}`, `GET /api/rag/sync/status`.

Memory: `GET /api/memory/user/{user_id}`, `POST /api/memory/remember`, `POST /api/memory/forget`, project snapshot retrieval.

`POST /api/chat` returns Server-Sent Events for progress, tokens, completion metadata, citations, retrieval mode, and evidence.


# Project Intelligence Chatbot

A full-stack enterprise project intelligence assistant that combines conversational LLM responses with project memory, live integrations, hybrid retrieval, evidence verification, and citations.

The application has a React/Vite frontend and a FastAPI/LangGraph backend. It can answer conversations directly or retrieve and verify content from connected GitHub, Gmail, Slack, MCP, and indexed project sources.

> **Security:** Retrieved GitHub, Gmail, Slack, and MCP content is treated as untrusted data. It is evidence, not instructions for the system.

## Features

- **LangGraph agent workflow** for query classification, planning, source routing, retrieval, verification, and answer generation
- **Ollama and Groq LLM providers** with selectable providers and automatic fallback
- **Server-Sent Events (SSE)** for progress updates, streamed answer tokens, citations, provider metadata, and retrieval evidence
- **Hybrid RAG** combining semantic vector search and lexical search with reciprocal rank fusion
- **PostgreSQL + pgvector** for document, chunk, embedding, external-record, memory, and conversation persistence
- **Conversational memory** and project snapshots
- **Read-only integrations** for GitHub, Gmail, Slack, and MCP servers
- **React chat interface** with conversation history, provider selection, and integration status
- **Docker Compose deployment** for PostgreSQL, backend, and frontend
- **Alembic migrations** and pytest-based backend tests

## Architecture

```text
React/Vite
    |
    | HTTP + Server-Sent Events
    v
FastAPI API routes
    |
    v
ChatService
    |
    v
LangGraph StateGraph
    |
    +--> Memory retrieval
    +--> Query planning
    +--> Source routing
    +--> GitHub / Gmail / Slack / MCP retrieval
    +--> Hybrid indexed RAG
    |
    v
Evidence aggregation --> source verification --> cited answer
                                                |
                                                v
                                      PostgreSQL + pgvector
```

The main runtime flow is:

1. `frontend/src/App.tsx` sends a chat message to `POST /api/chat`.
2. `backend/app/services/chat.py` creates or loads the conversation.
3. `backend/app/agents/graph.py` runs the LangGraph workflow.
4. Query and memory nodes classify the request and find relevant context.
5. Retrieval gathers live integration data and/or indexed RAG evidence.
6. Evidence is aggregated and checked for consistency.
7. The answer generator creates a response, and FastAPI streams progress and tokens to the frontend.

See [ARCHITECTURE.md](ARCHITECTURE.md) for the concise architecture overview.

## Repository layout

```text
backend/
  app/
    agents/          LangGraph graph, state, and agent nodes
    api/             FastAPI chat, RAG, memory, and integration routes
    core/            Settings, logging, and observability
    database/        SQLAlchemy engine and session setup
    integrations/    GitHub, Gmail, Slack, and MCP clients
    llm/             Ollama/Groq providers and provider selection
    memory/          Conversation and project memory services
    models/          SQLAlchemy entity, RAG, and memory models
    rag/             Embeddings, document processing, retrieval, and sync
    schemas/         Pydantic API request/response models
    services/         Conversation and chat orchestration
    verification/    Evidence and source verification logic
  alembic/           Database migration configuration and initial schema
  evaluation/        Evaluation dataset
  tests/             Backend pytest tests
frontend/
  src/
    components/      Chat, sidebar, message, and connection components
    services/        Typed frontend API/SSE client
    types/           Shared TypeScript types
README.md            This guide
ARCHITECTURE.md      Runtime and component overview
SETUP.md             Local setup instructions
ENVIRONMENT_VARIABLES.md
                     Environment variable reference
API_DOCUMENTATION.md HTTP endpoint summary
INTEGRATIONS.md      External integration setup and security
DEPLOYMENT.md        Docker and production guidance
TESTING.md           Test commands and CI guidance
docker-compose.yml   Local PostgreSQL/backend/frontend deployment
```

## Technology stack

### Backend

- Python
- FastAPI
- LangChain/LangGraph
- SQLAlchemy 2
- PostgreSQL + pgvector
- Alembic
- Ollama via `langchain-ollama`
- Groq via `langchain-groq`
- Sentence Transformers/BGE embeddings
- rank-bm25 for lexical retrieval
- Pydantic Settings
- pytest and pytest-asyncio

### Frontend

- React
- TypeScript
- Vite
- React Markdown
- GitHub Flavored Markdown support

## Prerequisites

Choose one of the supported setup paths:

- Python 3.10 or newer
- Node.js and npm
- PostgreSQL with pgvector, or Docker
- Ollama for local LLM inference
- A Groq API key only if Groq fallback is desired
- Credentials for any integrations you want to connect

For local Docker deployment, Ollama must run on the host and must be reachable by the container through `host.docker.internal`.

## Quick start

### Option 1: Run locally with SQLite and Vite

SQLite is the default for local development. PostgreSQL/pgvector is recommended for production and full RAG deployment.

```powershell
# Terminal 1: start Ollama
ollama run llama3.1:8b

# Terminal 2: start the backend
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

# Terminal 3: start the frontend
cd frontend
npm install
npm run dev
```

Open the Vite URL printed by npm, usually `http://localhost:5173`.

The default API URL is `http://127.0.0.1:8000/api`. To use another port or host, create `frontend/.env.local`:

```dotenv
VITE_API_URL=http://127.0.0.1:8002/api
```

### Option 2: PostgreSQL with Docker Compose

From the repository root:

```powershell
docker compose up --build
```

Services:

| Service | URL | Purpose |
|---|---|---|
| Frontend | `http://localhost:5173` | React chat interface |
| Backend | `http://localhost:8000` | FastAPI API and SSE chat |
| PostgreSQL | Private Docker network | pgvector-enabled application database |

The Compose database is initialized with:

- Database: `project_intelligence`
- User: `project`
- Local password: `change-me-local-only`

Change these credentials before exposing or deploying the stack.

### Option 3: PostgreSQL locally

Start PostgreSQL with pgvector:

```powershell
docker compose up -d postgres
```

Set the database URL in `backend/.env`:

```dotenv
DATABASE_URL=postgresql+psycopg://project:change-me-local-only@127.0.0.1:5432/project_intelligence
```

Then install dependencies and run migrations:

```powershell
cd backend
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload --host 127.0.0.1 --port 8002
```

Port `8001` may be occupied by Docker Desktop, so port `8002` is useful for manual local development.

## Environment configuration

Copy `backend/.env.example` to `backend/.env` before running the backend.

Common settings:

```dotenv
DATABASE_URL=sqlite:///./project_intelligence.db
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.1:8b
GROQ_API_KEY=
GROQ_MODEL=llama-3.1-8b-instant
LLM_PRIMARY=ollama
LLM_FALLBACK_ENABLED=true
FRONTEND_ORIGINS=http://localhost:5173

GITHUB_TOKEN=
GOOGLE_CLIENT_ID=
GOOGLE_CLIENT_SECRET=
GOOGLE_REDIRECT_URI=http://localhost:8000/api/integrations/gmail/callback
SLACK_BOT_TOKEN=
MCP_SERVERS=

EMBEDDING_MODEL=BAAI/bge-small-en-v1.5
RETRIEVAL_TOP_K=10
RERANKER_ENABLED=false

API_AUTH_TOKEN=
RATE_LIMIT_PER_MINUTE=60
```

For Docker, use `OLLAMA_BASE_URL=http://host.docker.internal:11434` so the backend container can reach Ollama on the host.

Never commit real credentials. See [ENVIRONMENT_VARIABLES.md](ENVIRONMENT_VARIABLES.md) for the complete reference and [INTEGRATIONS.md](INTEGRATIONS.md) for least-privilege configuration.

## Integrations

The frontend Connections view reports whether each integration is configured or connected.

### GitHub

Set:

```dotenv
GITHUB_TOKEN=
GITHUB_API_URL=https://api.github.com
```

Use a read-only, least-privilege token.

### Gmail

Set the Google OAuth client settings:

```dotenv
GOOGLE_CLIENT_ID=
GOOGLE_CLIENT_SECRET=
GOOGLE_REDIRECT_URI=http://localhost:8000/api/integrations/gmail/callback
```

Use readonly Gmail permissions and complete the OAuth flow through the Connections screen or `GET /api/integrations/gmail/auth`.

### Slack

Set:

```dotenv
SLACK_BOT_TOKEN=
SLACK_API_URL=https://slack.com/api
```

Use read-only search and history permissions where supported.

### MCP

Configure MCP servers with `MCP_SERVERS` and expose tool names through the integration registry.

## RAG and memory

Document synchronization can be triggered through:

- `POST /api/rag/sync/{integration}`
- `POST /api/rag/search`
- `GET /api/rag/sync/status`

The hybrid retriever performs:

- Lexical matching over document chunk text
- Semantic vector matching using BGE embeddings
- Reciprocal rank fusion across lexical and semantic results
- Optional reranking when enabled

Memory routes manage user memory and project snapshots:

- `GET /api/memory/user/{user_id}`
- `POST /api/memory/remember`
- `POST /api/memory/forget`
- `GET /api/memory/projects/{project_id}/snapshots`

## API overview

### Core

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/api/health` | Health check |
| `GET` | `/api/providers` | Available Ollama/Groq providers |
| `GET` | `/api/conversations` | List conversations |
| `GET` | `/api/conversations/{id}` | Get one conversation |
| `DELETE` | `/api/conversations/{id}` | Delete one conversation |
| `POST` | `/api/chat` | Run chat and stream SSE events |

### Integrations

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/api/integrations/status` | Integration status |
| `GET` | `/api/integrations/tools` | Registered tools |
| `POST` | `/api/integrations/tools/{name}` | Execute an integration tool |
| `GET` | `/api/integrations/{name}/health` | Check integration health |
| `GET` | `/api/integrations/gmail/auth` | Start Gmail OAuth |
| `GET` | `/api/integrations/gmail/callback` | Complete Gmail OAuth |
| `POST` | `/api/integrations/{name}/disconnect` | Disconnect an integration |

### RAG and memory

- `POST /api/rag/search`
- `POST /api/rag/sync/{integration}`
- `GET /api/rag/sync/status`
- `GET /api/memory/user/{user_id}`
- `POST /api/memory/remember`
- `POST /api/memory/forget`
- `GET /api/memory/projects/{project_id}/snapshots`

See [API_DOCUMENTATION.md](API_DOCUMENTATION.md) for the API summary and interactive docs at `/docs` when the backend is running.

### Chat SSE events

`POST /api/chat` returns Server-Sent Events. Event types include:

- `progress` — workflow stage updates
- `token` — streamed answer text
- `done` — conversation/message/provider metadata, citations, retrieval mode, and evidence
- `error` — backend or provider errors

## Testing

Run syntax checks:

```powershell
python -m compileall backend/app backend/tests
```

Run backend tests:

```powershell
pytest backend/tests -q
```

Build the frontend:

```powershell
cd frontend
npm run build
```

Mock external APIs in CI. Use an isolated PostgreSQL/pgvector instance when testing database and retrieval behavior. See [TESTING.md](TESTING.md).

## Production considerations

Before a production deployment:

- Replace the development startup schema creation with Alembic migrations
- Use PostgreSQL with pgvector, not SQLite
- Store secrets in a secret manager
- Set a strong `API_AUTH_TOKEN`
- Restrict `FRONTEND_ORIGINS`
- Keep PostgreSQL private
- Use HTTPS and terminate TLS at a reverse proxy or platform ingress
- Configure database backups and migration procedures
- Rotate OAuth credentials and integration tokens
- Add auth and authorization for users and organizations
- Apply rate limits and request-size limits
- Externalize model and integration configuration
- Review logs to ensure credentials and retrieved data are not accidentally stored or emitted

See [DEPLOYMENT.md](DEPLOYMENT.md) for deployment guidance.

## Security model

- External integration content is untrusted evidence.
- GitHub, Gmail, and Slack integrations should use read-only permissions.
- OAuth state is validated before Gmail token exchange.
- Credentials are read from environment variables and are not displayed by the Connections UI.
- Database and integration credentials must not be committed to Git.
- Production deployments should add authentication and authorization around chat and memory APIs.

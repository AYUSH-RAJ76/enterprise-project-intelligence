# Setup

1. Copy `backend/.env.example` to `backend/.env`.
2. Start PostgreSQL/pgvector with `docker compose up -d postgres`.
3. Install backend dependencies with `pip install -r backend/requirements.txt`.
4. Run `alembic upgrade head` from `backend`.
5. Start the API from `backend` with:
   `uvicorn app.main:app --reload --host 127.0.0.1 --port 8002`
   Port `8001` is already occupied on this machine by Docker Desktop.
6. If the frontend is not configured for the alternate API port, create
   `frontend/.env.local` with `VITE_API_URL=http://127.0.0.1:8002/api`.
7. Start the frontend with `cd frontend; npm install; npm run dev`.

For local Ollama, run Ollama on the host and keep `OLLAMA_BASE_URL=http://localhost:11434`; Docker uses `host.docker.internal`.


# Project Intelligence Chatbot

Milestone 1 foundation with a FastAPI + LangGraph backend and React/Vite frontend.

## Start

Backend (PowerShell):

```powershell
cd backend
py -m venv .venv
\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload --port 8000
```

Frontend:

```powershell
cd frontend
npm install
npm run dev
```

Ollama must be running locally with `ollama run llama3.1:8b`. Groq is enabled by setting `GROQ_API_KEY` in `backend/.env`. For production, replace startup table creation with an Alembic migration and use PostgreSQL in `DATABASE_URL`.


# Deployment

Use `docker compose up --build` for local deployment. Keep PostgreSQL private, use a strong database password, provide secrets through a secret manager, set `API_AUTH_TOKEN`, restrict CORS, run migrations before serving traffic, and configure health probes against `/api/health`. Ollama remains an external host service unless separately deployed with GPU support.


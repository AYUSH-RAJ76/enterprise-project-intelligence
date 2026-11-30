# Architecture

The frontend calls FastAPI. FastAPI persists conversations and invokes a LangGraph StateGraph. The graph classifies intent, retrieves memory, routes live integrations and hybrid indexed retrieval, verifies evidence, detects conflicts, and generates a cited answer. PostgreSQL stores conversations, external records, pgvector embeddings, synchronization state, memory, and snapshots.

```text
React -> FastAPI -> LangGraph -> {Memory, Live Integrations, Hybrid RAG}
                         |-> Evidence verification/conflict detection -> cited answer
                         `-> PostgreSQL + pgvector
```

Retrieved GitHub, Gmail, Slack and MCP content is untrusted data and is never treated as instructions.


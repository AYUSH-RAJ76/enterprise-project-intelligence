"""PostgreSQL LangGraph checkpointer factory.

The optional dependency is loaded lazily so local development can still run with SQLite.
"""
def create_postgres_checkpointer(database_url: str):
    from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
    return AsyncPostgresSaver.from_conn_string(database_url)


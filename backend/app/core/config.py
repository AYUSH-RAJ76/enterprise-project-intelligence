from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "sqlite:///./project_intelligence.db"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.1:8b"
    groq_api_key: str = ""
    groq_model: str = "llama-3.1-8b-instant"
    llm_primary: str = "ollama"
    llm_fallback_enabled: bool = True
    llm_timeout_seconds: float = 60
    llm_max_retries: int = 2
    frontend_origins: str = "http://localhost:5173"
    github_token: str = ""
    github_api_url: str = "https://api.github.com"
    google_client_id: str = ""
    google_client_secret: str = ""
    google_redirect_uri: str = "http://localhost:8000/api/integrations/gmail/callback"
    slack_bot_token: str = ""
    slack_api_url: str = "https://slack.com/api"
    integration_encryption_key: str = ""
    mcp_servers: str = ""
    embedding_model: str = "BAAI/bge-small-en-v1.5"
    embedding_provider: str = "bge"
    reranker_enabled: bool = False
    retrieval_top_k: int = 10
    checkpoint_database_url: str = ""
    api_auth_token: str = ""
    rate_limit_per_minute: int = 60
    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False, extra="ignore")

    @property
    def cors_origins(self) -> list[str]:
        return [x.strip() for x in self.frontend_origins.split(",") if x.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()


from abc import ABC, abstractmethod
from datetime import datetime, timezone
from typing import Any
import logging

logger = logging.getLogger(__name__)

def utc_now() -> str: return datetime.now(timezone.utc).isoformat()

class IntegrationError(RuntimeError):
    def __init__(self, integration: str, message: str, status_code: int | None = None):
        super().__init__(message); self.integration, self.status_code = integration, status_code

class IntegrationTool(ABC):
    name: str
    integration: str
    description: str
    read_only: bool = True

    @abstractmethod
    async def execute(self, **kwargs) -> list[dict[str, Any]]: raise NotImplementedError

class BaseIntegration(ABC):
    name: str
    display_name: str
    scopes: tuple[str, ...] = ()
    def __init__(self, settings): self.settings = settings; self.last_success: str | None = None; self.last_error: str | None = None
    @abstractmethod
    async def verify_connection(self) -> dict[str, Any]: raise NotImplementedError
    @abstractmethod
    def tools(self) -> list[IntegrationTool]: raise NotImplementedError
    def status(self) -> dict[str, Any]:
        return {"integration": self.name, "display_name": self.display_name, "connected": self.is_configured(), "authenticated": self.is_configured(), "last_success": self.last_success, "error": self.last_error, "read_only": True}
    @abstractmethod
    def is_configured(self) -> bool: raise NotImplementedError


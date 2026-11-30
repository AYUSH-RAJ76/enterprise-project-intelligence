import secrets
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.core.config import get_settings
from app.integrations.base import IntegrationError
from app.integrations.registry import IntegrationRegistry

router = APIRouter(prefix="/api/integrations")
registry = IntegrationRegistry(get_settings())
oauth_states: dict[str, str] = {}

class ToolRequest(BaseModel): arguments: dict = {}

@router.get("/status")
def status(): return registry.statuses()

@router.get("/tools")
def tools(integration: str | None = None): return registry.tools(integration)

@router.get("/{integration}/health")
async def health(integration: str):
    client = registry.integrations.get(integration)
    if not client: raise HTTPException(404, "Unknown integration")
    try: return {"integration": integration, "connected": True, "details": await client.verify_connection()}
    except IntegrationError as exc: client.last_error = str(exc); raise HTTPException(502, str(exc))

@router.post("/tools/{tool_name:path}")
async def execute_tool(tool_name: str, request: ToolRequest):
    try: return await registry.execute(tool_name, request.arguments)
    except IntegrationError as exc: raise HTTPException(400, str(exc))

@router.get("/gmail/auth")
def gmail_auth():
    client = registry.integrations["gmail"]; state = secrets.token_urlsafe(32); oauth_states[state] = "gmail"
    return {"authorization_url": client.authorization_url(state)}

@router.get("/gmail/callback")
async def gmail_callback(code: str, state: str):
    if oauth_states.pop(state, None) != "gmail": raise HTTPException(400, "Invalid OAuth state")
    try: return await registry.integrations["gmail"].exchange_code(code)
    except IntegrationError as exc: raise HTTPException(502, str(exc))

@router.post("/{integration}/disconnect")
def disconnect(integration: str):
    client = registry.integrations.get(integration)
    if not client: raise HTTPException(404, "Unknown integration")
    if integration == "gmail": client.access_token = client.refresh_token = None
    if integration == "slack": client.token = ""
    return {"integration": integration, "disconnected": True}


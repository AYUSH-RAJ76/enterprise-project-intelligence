import asyncio, logging
from typing import Any
import httpx
from app.integrations.base import IntegrationError, IntegrationTool

logger = logging.getLogger(__name__)

class MCPClientManager:
    """Small JSON-RPC MCP client. Servers are configured as name=url pairs in MCP_SERVERS."""
    def __init__(self, settings):
        self.settings = settings; self.servers = self._parse(settings.mcp_servers); self.discovered: dict[str, list[dict]] = {}
    def _parse(self, value):
        return {part.split("=", 1)[0]: part.split("=", 1)[1] for part in value.split(",") if "=" in part}
    async def _rpc(self, url: str, method: str, params: dict | None = None):
        try:
            async with httpx.AsyncClient(timeout=20) as client:
                response = await client.post(url, json={"jsonrpc": "2.0", "id": 1, "method": method, "params": params or {}})
        except (httpx.HTTPError, asyncio.TimeoutError) as exc: raise IntegrationError("mcp", str(exc)) from exc
        if response.status_code >= 400: raise IntegrationError("mcp", response.text, response.status_code)
        payload = response.json()
        if payload.get("error"): raise IntegrationError("mcp", str(payload["error"]))
        return payload.get("result", {})
    async def discover_tools(self, server: str):
        if server not in self.servers: raise IntegrationError("mcp", f"Unknown MCP server: {server}")
        result = await self._rpc(self.servers[server], "tools/list"); self.discovered[server] = result.get("tools", []); return self.discovered[server]
    async def execute(self, server: str, tool: str, arguments: dict[str, Any]):
        tools = self.discovered.get(server) or await self.discover_tools(server); spec = next((x for x in tools if x.get("name") == tool), None)
        if not spec: raise IntegrationError("mcp", f"Tool not found: {tool}")
        schema = spec.get("inputSchema", {}); required = schema.get("required", []); missing = [x for x in required if x not in arguments]
        if missing: raise IntegrationError("mcp", f"Missing required arguments: {', '.join(missing)}")
        logger.info("Executing MCP tool %s/%s", server, tool); return await self._rpc(self.servers[server], "tools/call", {"name": tool, "arguments": arguments})


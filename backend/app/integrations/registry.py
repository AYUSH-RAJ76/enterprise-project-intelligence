from typing import Any
from app.integrations.base import IntegrationError
from app.integrations.github.service import GitHubIntegration
from app.integrations.gmail.service import GmailIntegration
from app.integrations.slack.service import SlackIntegration
from app.integrations.mcp.manager import MCPClientManager

class IntegrationRegistry:
    def __init__(self, settings):
        self.integrations = {"github": GitHubIntegration(settings), "gmail": GmailIntegration(settings), "slack": SlackIntegration(settings)}
        self.mcp = MCPClientManager(settings)
    def statuses(self): return [item.status() for item in self.integrations.values()]
    def tools(self, integration: str | None = None):
        values = [tool for client in self.integrations.values() if not integration or client.name == integration for tool in client.tools()]
        return [{"name": x.name, "integration": x.integration, "description": x.description, "read_only": x.read_only} for x in values]
    async def execute(self, name: str, arguments: dict[str, Any]):
        integration, _, tool_name = name.partition("."); client = self.integrations.get(integration)
        if not client: raise IntegrationError("registry", f"Unknown integration: {integration}")
        tool = next((x for x in client.tools() if x.name == name), None)
        if not tool: raise IntegrationError(integration, f"Unknown tool: {name}")
        return {"tool": name, "integration": integration, "results": await tool.execute(**arguments)}


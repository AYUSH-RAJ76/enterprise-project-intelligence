import httpx
from app.integrations.base import BaseIntegration, IntegrationError, IntegrationTool

class SlackIntegration(BaseIntegration):
    name, display_name = "slack", "Slack"
    def __init__(self, settings): super().__init__(settings); self.token = settings.slack_bot_token; self.base = settings.slack_api_url.rstrip("/")
    def is_configured(self): return bool(self.token)
    async def call(self, method, **params):
        if not self.token: raise IntegrationError(self.name, "SLACK_BOT_TOKEN is not configured")
        async with httpx.AsyncClient(timeout=20) as client: response = await client.post(f"{self.base}/{method}", headers={"Authorization": f"Bearer {self.token}"}, data=params)
        if response.status_code >= 400 or not response.json().get("ok"): raise IntegrationError(self.name, response.text, response.status_code)
        return response.json()
    async def verify_connection(self): data = await self.call("auth.test"); self.last_success = __import__('datetime').datetime.now(__import__('datetime').timezone.utc).isoformat(); self.last_error = None; return data
    async def search(self, query: str):
        # search.messages is not available to bot tokens. Search messages in
        # conversations the bot can read instead.
        channels = await self.call("conversations.list", limit=200, exclude_archived="true", types="public_channel,private_channel,mpim,im")
        terms = [term for term in query.lower().split() if term]
        matches = []
        for channel in channels.get("channels", []):
            history = await self.call("conversations.history", channel=channel["id"], limit=100)
            for message in history.get("messages", []):
                content = message.get("text") or ""
                if not terms or all(term in content.lower() for term in terms):
                    matches.append({"integration": "slack", "workspace": None, "channel": channel.get("name"), "content": content, "author": message.get("username") or message.get("user"), "timestamp": message.get("ts"), "thread_id": message.get("thread_ts") or message.get("ts"), "permalink": None, "external_id": f"{channel['id']}:{message.get('ts')}"})
        return matches[:50]
    async def channels(self):
        data = await self.call("conversations.list", limit=200); return [{"integration": "slack", "channel": x.get("name"), "content": None, "author": None, "timestamp": None, "thread_id": None, "permalink": None, "external_id": x.get("id"), "is_private": x.get("is_private")} for x in data.get("channels", [])]
    def tools(self): return [SlackTool("slack.search_messages", "Search Slack messages", self.search), SlackTool("slack.list_channels", "List Slack channels", self.channels)]

class SlackTool(IntegrationTool):
    integration = "slack"
    def __init__(self, name, description, fn): self.name, self.description, self.fn = name, description, fn
    async def execute(self, **kwargs):
        if self.name.endswith("search_messages") and not kwargs.get("query"): raise IntegrationError(self.integration, "query is required")
        return await self.fn(**kwargs)


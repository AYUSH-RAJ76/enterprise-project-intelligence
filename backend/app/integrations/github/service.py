from typing import Any
import httpx
from app.integrations.base import BaseIntegration, IntegrationError, IntegrationTool

def normalize(item: dict[str, Any], kind: str, url_key: str = "html_url") -> dict[str, Any]:
    return {"integration": "github", "type": kind, "repository": item.get("full_name") or item.get("repository", {}).get("full_name"), "title": item.get("name") or item.get("title") or item.get("message"), "description": item.get("description"), "author": (item.get("user") or item.get("author") or {}).get("login") if isinstance(item.get("user") or item.get("author"), dict) else item.get("author"), "created_at": item.get("created_at") or item.get("commit", {}).get("author", {}).get("date"), "updated_at": item.get("updated_at"), "state": item.get("state"), "source_url": item.get(url_key), "external_id": str(item.get("id") or item.get("node_id") or item.get("number"))}

class GitHubClient(BaseIntegration):
    name, display_name = "github", "GitHub"
    def __init__(self, settings): super().__init__(settings); self.base = settings.github_api_url.rstrip("/")
    def is_configured(self): return bool(self.settings.github_token)
    def headers(self): return {"Accept": "application/vnd.github+json", "Authorization": f"Bearer {self.settings.github_token}"} if self.settings.github_token else {"Accept": "application/vnd.github+json"}
    async def request(self, path, params=None):
        try:
            async with httpx.AsyncClient(timeout=20) as client: response = await client.get(f"{self.base}{path}", headers=self.headers(), params=params)
        except httpx.HTTPError as exc: raise IntegrationError(self.name, str(exc)) from exc
        if response.status_code >= 400: raise IntegrationError(self.name, response.text, response.status_code)
        return response.json()
    async def verify_connection(self):
        data = await self.request("/user"); self.last_success = __import__('datetime').datetime.now(__import__('datetime').timezone.utc).isoformat(); self.last_error = None
        return {"login": data.get("login"), "name": data.get("name")}
    async def search_repositories(self, query: str): return [normalize(x, "repository") for x in (await self.request("/search/repositories", {"q": query})).get("items", [])]
    async def repository(self, owner: str, repo: str): return [normalize(await self.request(f"/repos/{owner}/{repo}"), "repository")]
    async def commits(self, owner: str, repo: str, query: str | None = None): return [normalize(x, "commit") for x in await self.request(f"/repos/{owner}/{repo}/commits", {"q": query} if query else None)]
    async def search_commits(self, query: str): return [normalize(x, "commit") for x in (await self.request("/search/commits", {"q": query})).get("items", [])]
    async def pull_requests(self, owner: str = "", repo: str = "", state: str = "open"):
        if owner and repo: data = await self.request(f"/repos/{owner}/{repo}/pulls", {"state": state})
        else: data = (await self.request("/search/issues", {"q": f"is:pr state:{state}"})).get("items", [])
        return [normalize(x, "pull_request") for x in data]
    async def my_pull_requests(self, state: str = "open"):
        user = await self.request("/user")
        login = user.get("login")
        if not login: raise IntegrationError(self.name, "Unable to identify the authenticated GitHub user")
        data = (await self.request("/search/issues", {"q": f"author:{login} is:pr state:{state}", "sort": "updated", "order": "desc"})).get("items", [])
        return [normalize(x, "pull_request") for x in data]
    async def pull_request(self, owner: str, repo: str, number: int): return [normalize(await self.request(f"/repos/{owner}/{repo}/pulls/{number}"), "pull_request")]
    async def issues(self, owner: str = "", repo: str = "", query: str | None = None):
        if owner and repo: data = await self.request(f"/repos/{owner}/{repo}/issues", {"q": query} if query else None)
        else: data = (await self.request("/search/issues", {"q": query or "is:issue"})).get("items", [])
        return [normalize(x, "issue") for x in data]
    async def issue(self, owner: str, repo: str, number: int): return [normalize(await self.request(f"/repos/{owner}/{repo}/issues/{number}"), "issue")]
    def tools(self):
        return [GitHubTool("github.search_repositories", "Search repositories", self.search_repositories, ["query"]), GitHubTool("github.repository", "Retrieve repository information", self.repository, ["owner", "repo"]), GitHubTool("github.list_commits", "List repository commits", self.commits, ["owner", "repo"]), GitHubTool("github.search_commits", "Search commits", self.search_commits, ["query"]), GitHubTool("github.list_pull_requests", "List pull requests", self.pull_requests, []), GitHubTool("github.my_pull_requests", "List pull requests authored by the authenticated user, newest first", self.my_pull_requests, []), GitHubTool("github.pull_request", "Retrieve pull request details", self.pull_request, ["owner", "repo", "number"]), GitHubTool("github.search_issues", "Search repository issues", self.issues, []), GitHubTool("github.issue", "Retrieve issue details", self.issue, ["owner", "repo", "number"])]

class GitHubTool(IntegrationTool):
    integration = "github"
    def __init__(self, name, description, fn, required): self.name, self.description, self.fn, self.required = name, description, fn, required
    async def execute(self, **kwargs):
        missing = [x for x in self.required if not kwargs.get(x)]
        if missing: raise IntegrationError(self.integration, f"Missing required arguments: {', '.join(missing)}")
        return await self.fn(**kwargs)

GitHubIntegration = GitHubClient


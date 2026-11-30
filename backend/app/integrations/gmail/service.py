from datetime import datetime, timedelta
from email.utils import parsedate_to_datetime
import base64
import re
from typing import Any

import httpx

from app.integrations.base import BaseIntegration, IntegrationError, IntegrationTool


class GmailIntegration(BaseIntegration):
    name, display_name = "gmail", "Gmail"
    scopes = ("https://www.googleapis.com/auth/gmail.readonly",)

    def __init__(self, settings):
        super().__init__(settings)
        self.access_token = None
        self.refresh_token = None

    def is_configured(self):
        # OAuth client settings allow starting the login flow, but do not mean
        # that this backend process currently has an authenticated Gmail token.
        return bool(self.access_token)

    def authorization_url(self, state: str):
        from urllib.parse import urlencode
        return "https://accounts.google.com/o/oauth2/v2/auth?" + urlencode({
            "client_id": self.settings.google_client_id,
            "redirect_uri": self.settings.google_redirect_uri,
            "response_type": "code",
            "scope": " ".join(self.scopes),
            "access_type": "offline",
            "prompt": "consent",
            "state": state,
        })

    async def exchange_code(self, code: str):
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.post("https://oauth2.googleapis.com/token", data={
                "code": code,
                "client_id": self.settings.google_client_id,
                "client_secret": self.settings.google_client_secret,
                "redirect_uri": self.settings.google_redirect_uri,
                "grant_type": "authorization_code",
            })
        if response.status_code >= 400:
            raise IntegrationError(self.name, response.text, response.status_code)
        payload = response.json()
        self.access_token = payload.get("access_token")
        self.refresh_token = payload.get("refresh_token")
        return {"authenticated": True}

    async def request(self, path, params=None):
        if not self.access_token:
            raise IntegrationError(self.name, "Gmail is not authenticated")
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.get(
                f"https://gmail.googleapis.com/gmail/v1/users/me{path}",
                headers={"Authorization": f"Bearer {self.access_token}"},
                params=params,
            )
        if response.status_code >= 400:
            raise IntegrationError(self.name, response.text, response.status_code)
        return response.json()

    async def verify_connection(self):
        data = await self.request("/profile")
        self.last_success = datetime.now().astimezone().isoformat()
        self.last_error = None
        return data

    def _natural_language_query(self, query: str) -> tuple[str, int]:
        """Translate common chat wording into Gmail search syntax and a result limit."""
        text = query.strip()
        lower = text.lower()
        count_match = re.search(r"\b(\d+)\b", lower)
        limit = min(max(int(count_match.group(1)), 1), 50) if count_match else 50
        filters: list[str] = []

        local_today = datetime.now().astimezone().date()
        if "today" in lower:
            tomorrow = local_today + timedelta(days=1)
            filters.extend([f"after:{local_today:%Y/%m/%d}", f"before:{tomorrow:%Y/%m/%d}"])
        elif "yesterday" in lower:
            yesterday = local_today - timedelta(days=1)
            filters.extend([f"after:{yesterday:%Y/%m/%d}", f"before:{local_today:%Y/%m/%d}"])
        elif "this week" in lower:
            week_start = local_today - timedelta(days=local_today.weekday())
            filters.append(f"after:{week_start:%Y/%m/%d}")

        # Generic recency wording should not be sent as literal Gmail keywords.
        if any(term in lower for term in ("latest", "newest", "recent")):
            filters.append("in:anywhere")

        cleaned = re.sub(r"\b(my|latest|newest|recent|emails?|mails?|messages?|from today|today|yesterday|this week|show|find|get|give me)\b", " ", lower)
        cleaned = re.sub(r"\b\d+\b", " ", cleaned)
        cleaned = re.sub(r"\s+", " ", cleaned).strip()
        if cleaned and not filters:
            filters.append(cleaned)
        return " ".join(filters), limit

    async def search(self, query: str):
        gmail_query, limit = self._natural_language_query(query)
        return await self._messages(gmail_query, limit)

    async def _messages(self, query: str, limit: int = 50):
        data = await self.request("/messages", {"q": query, "maxResults": limit})
        results = []
        for item in data.get("messages", []):
            results.extend(await self.details(item["id"]))
        results.sort(key=self._received_sort_key, reverse=True)
        return results[:limit]

    @staticmethod
    def _received_sort_key(item: dict[str, Any]):
        value = item.get("received_at")
        if not value:
            return datetime.min.astimezone()
        try:
            parsed = parsedate_to_datetime(value)
            return parsed if parsed.tzinfo else parsed.astimezone()
        except (TypeError, ValueError, OverflowError):
            return datetime.min.astimezone()

    async def details(self, message_id: str):
        item = await self.request(f"/messages/{message_id}", {
            "format": "metadata",
            "metadataHeaders": ["Subject", "From", "To", "Date"],
        })
        headers = {h["name"].lower(): h["value"] for h in item.get("payload", {}).get("headers", [])}
        return [{
            "integration": "gmail",
            "subject": headers.get("subject"),
            "sender": headers.get("from"),
            "recipients": headers.get("to"),
            "received_at": headers.get("date"),
            "snippet": item.get("snippet"),
            "thread_id": item.get("threadId"),
            "source_url": f"https://mail.google.com/mail/u/0/#all/{message_id}",
            "external_id": message_id,
            "attachments": [
                {"filename": p.get("filename"), "mime_type": p.get("mimeType")}
                for p in item.get("payload", {}).get("parts", [])
                if p.get("filename")
            ],
        }]

    def tools(self):
        return [
            GmailTool("gmail.search_emails", "Search read-only email", self.search),
            GmailTool("gmail.email_details", "Retrieve email metadata and attachment metadata", self.details),
        ]


class GmailTool(IntegrationTool):
    integration = "gmail"

    def __init__(self, name, description, fn):
        self.name, self.description, self.fn = name, description, fn

    async def execute(self, **kwargs):
        if not kwargs.get("query") and self.name.endswith("search_emails"):
            raise IntegrationError(self.integration, "query is required")
        if self.name.endswith("details") and not kwargs.get("message_id"):
            raise IntegrationError(self.integration, "message_id is required")
        return await self.fn(**kwargs)

# Integrations

GitHub uses `GITHUB_TOKEN` with read-only API access. Gmail uses Google OAuth with the readonly scope. Slack uses `SLACK_BOT_TOKEN` with read-only search/history scopes. MCP servers are configured using `MCP_SERVERS=name=url`.

Never commit credentials. Configure least-privilege scopes and rotate tokens outside the application.


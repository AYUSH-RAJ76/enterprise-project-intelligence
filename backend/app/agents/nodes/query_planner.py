from app.agents.state import Subtask
def plan_query(state):
    q = state["user_query"]; tasks: list[Subtask] = []
    for integration in state.get("selected_integrations", []):
        if integration == "github":
            lower_q = q.lower()
            if any(x in lower_q for x in ("issue", "blocker")):
                tool, args = "github.search_issues", {"owner": "", "repo": "", "query": q}
            elif any(x in lower_q for x in ("my", "mine", "latest")) and "pull" in lower_q:
                tool, args = "github.my_pull_requests", {"state": "open"}
            else:
                tool, args = "github.list_pull_requests", {"owner": "", "repo": "", "state": "open"}
        elif integration == "gmail": tool, args = "gmail.search_emails", {"query": q}
        else: tool, args = "slack.search_messages", {"query": q}
        tasks.append({"id": f"task-{len(tasks)+1}", "question": q, "integration": integration, "tool": tool, "arguments": args})
    if not tasks and state["query_intent"] != "conversational": tasks.append({"id": "task-1", "question": q, "integration": "slack", "tool": "slack.search_messages", "arguments": {"query": q}})
    return {"subtasks": tasks, "progress": [{"stage": "plan", "message": f"Planned {len(tasks)} retrieval task(s)"}]}


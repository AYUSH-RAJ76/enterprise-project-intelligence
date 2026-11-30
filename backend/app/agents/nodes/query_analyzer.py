def analyze_query(state):
    query = state["user_query"].lower()
    has = {name: any(word in query for word in words) for name, words in {"github": ("github", "pull request", "pull requests", "issues", "commits", "repository", "unresolved"), "gmail": ("gmail", "email", "emails", "mail", "decisions", "approval"), "slack": ("slack", "discussed", "discussion", "messages", "team", "blockers")}.items()}
    selected = [name for name, found in has.items() if found]
    if not selected: intent = "conversational"
    elif len(selected) > 1: intent = "multi_source"
    elif selected[0] == "github": intent = "github"
    elif selected[0] == "gmail": intent = "gmail"
    else: intent = "slack"
    if any(x in query for x in ("compare", "across", "identify", "analyze", "unresolved", "latest")): intent = "complex_analytical" if len(selected) > 1 else intent
    return {"query_intent": intent, "selected_integrations": selected, "progress": [{"stage": "analyze", "message": f"Classified as {intent}"}]}


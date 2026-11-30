def route_sources(state):
    return {"selected_integrations": list(dict.fromkeys(state.get("selected_integrations", []))), "progress": [{"stage": "route", "message": "Selected sources: " + (", ".join(state.get("selected_integrations", [])) or "none")}]}


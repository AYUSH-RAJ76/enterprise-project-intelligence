def retrieve_memory(state, memory_service=None):
    if not memory_service or not state.get("user_id"): return {"memory_context": [], "memory_retrieved": False}
    context = memory_service.retrieve(state["user_id"], state["user_query"])
    return {"memory_context": context, "memory_retrieved": bool(context), "progress": [{"stage": "memory", "message": f"Retrieved {len(context)} relevant memories"}]}


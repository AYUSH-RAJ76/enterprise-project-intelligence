import asyncio
from app.agents.nodes.retrieval import retrieve

async def hybrid_retrieve(state, registry=None, indexed=None):
    query = state["user_query"]; intent = state.get("query_intent", "")
    wants_live = any(x in query.lower() for x in ("latest", "current", "now", "today", "status"))
    wants_index = bool(indexed) and (not wants_live or len(state.get("selected_integrations", [])) > 1)
    indexed_task = asyncio.to_thread(indexed.hybrid, query, 10) if wants_index else None
    live_task = retrieve(state, registry) if registry and (wants_live or not wants_index) else None
    results = await asyncio.gather(*[x for x in (indexed_task, live_task) if x], return_exceptions=True)
    evidence, errors = [], []
    for result in results:
        if isinstance(result, Exception): errors.append(str(result)); continue
        if "retrieved_evidence" in result: evidence.extend(result["retrieved_evidence"]); errors.extend(result.get("retrieval_errors", []))
        else:
            for item in result: item["retrieval_mode"] = "indexed"; evidence.append(item)
    return {"retrieved_evidence": evidence, "retrieval_errors": errors, "retrieval_mode": "hybrid" if indexed_task and live_task else ("indexed" if indexed_task else "live"), "progress": [{"stage": "retrieve", "message": f"Hybrid retrieval collected {len(evidence)} record(s)"}]}


import hashlib
def aggregate_evidence(state):
    normalized, seen = [], set()
    for item in state.get("retrieved_evidence", []):
        external = str(item.get("external_id") or item.get("message_id") or item.get("id") or hashlib.sha1(repr(item).encode()).hexdigest())
        key = f'{item.get("integration", "unknown")}:{external}'
        if key in seen: continue
        seen.add(key); content = item.get("content") or item.get("snippet") or item.get("description") or item.get("title") or ""
        normalized.append({"evidence_id": hashlib.sha1(key.encode()).hexdigest(), "source": item.get("integration", "unknown"), "external_record_id": external, "content": content, "title": item.get("title") or item.get("subject"), "timestamp": item.get("timestamp") or item.get("created_at") or item.get("received_at"), "author": item.get("author") or item.get("sender"), "source_url": item.get("source_url") or item.get("permalink"), "relevance_score": 1.0, "metadata": item})
    citations = [{"evidence_id": x["evidence_id"], "source": x["source"], "url": x["source_url"], "external_record_id": x["external_record_id"]} for x in normalized]
    return {"retrieved_evidence": normalized, "citation_metadata": citations, "progress": [{"stage": "aggregate", "message": f"Aggregated {len(normalized)} unique evidence record(s)"}]}


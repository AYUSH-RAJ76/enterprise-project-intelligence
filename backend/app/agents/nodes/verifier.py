def verify(state):
    evidence = state.get("retrieved_evidence", [])
    return {"verification_result": {"sufficient": bool(evidence) or state.get("query_intent") == "conversational", "evidence_count": len(evidence), "errors": state.get("retrieval_errors", [])}, "progress": [{"stage": "verify", "message": "Evidence verified" if evidence else "Evidence is limited"}]}


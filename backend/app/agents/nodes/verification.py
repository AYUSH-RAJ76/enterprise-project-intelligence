from app.verification.evidence import verify_evidence, detect_conflicts
def verify_sources(state):
    evidence = state.get("retrieved_evidence", [])
    verification = verify_evidence(evidence); conflicts = detect_conflicts(evidence)
    return {"verification_result": {**verification, "conflicts": conflicts}, "progress": [{"stage": "verify", "message": f"Verified {len(evidence)} evidence record(s); detected {len(conflicts)} conflict(s)"}]}


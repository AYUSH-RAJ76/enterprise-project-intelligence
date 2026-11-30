from app.verification.evidence import verify_evidence
def score_citations(answer: str, evidence: list[dict]) -> float:
    ids = {x.get("evidence_id") for x in evidence}; cited = {token[1:-1] for token in answer.split() if token.startswith("[") and token.endswith("]")}; return len(cited & ids) / max(1, len(cited))


from app.verification.evidence import verify_evidence, detect_conflicts

def test_verification_preserves_source_url_and_rejects_missing_content():
    result = verify_evidence([{"evidence_id":"1", "content":"closed", "source_url":"https://example.test/1", "timestamp":"2026-01-01T00:00:00+00:00"}, {"evidence_id":"2", "content":""}])
    assert result["claims"][0]["source_available"] is True
    assert result["unsupported_count"] == 1

def test_conflict_detection_keeps_both_sources():
    result = detect_conflicts([{"evidence_id":"1","source":"slack","content":"Project X is blocked","timestamp":"2026-01-02T00:00:00+00:00","source_url":"s"},{"evidence_id":"2","source":"github","content":"Project X is closed","timestamp":"2026-01-03T00:00:00+00:00","source_url":"g"}])
    assert result and len(result[0]["records"]) == 2


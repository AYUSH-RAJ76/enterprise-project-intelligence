from app.rag.processing import chunk_content, normalize_content
from app.agents.nodes.evidence_aggregator import aggregate_evidence

def test_normalization_and_chunking():
    assert normalize_content(" a  b ") == "a b"
    assert len(chunk_content("x" * 2000, "slack", size=400)) > 1

def test_evidence_deduplicates_by_source_and_external_id():
    result = aggregate_evidence({"retrieved_evidence": [{"integration": "github", "external_id": "1", "content": "same"}, {"integration": "github", "external_id": "1", "content": "same"}]})
    assert len(result["retrieved_evidence"]) == 1
    assert result["citation_metadata"][0]["source"] == "github"


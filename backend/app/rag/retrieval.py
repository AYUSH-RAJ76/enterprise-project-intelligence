import math, re
from sqlalchemy import select
from app.models.rag import Document, DocumentChunk, Embedding, ExternalRecord

def _tokens(text): return set(re.findall(r"\w+", (text or "").lower()))
def _cosine(a, b):
    if not a or not b: return 0.0
    return sum(x*y for x,y in zip(a,b)) / ((math.sqrt(sum(x*x for x in a))*math.sqrt(sum(y*y for y in b))) or 1)

class HybridRetriever:
    def __init__(self, db, embeddings, reranker=None): self.db, self.embeddings, self.reranker = db, embeddings, reranker
    def lexical(self, query, top_k=10):
        terms = _tokens(query); rows = self.db.scalars(select(DocumentChunk)).all(); scored=[]
        for row in rows:
            overlap = len(terms & _tokens(row.search_text))
            if overlap: scored.append((overlap / max(1, len(terms)), row))
        return [self._result(row, score, "lexical") for score, row in sorted(scored, key=lambda x:x[0], reverse=True)[:top_k]]
    def semantic(self, query, top_k=10):
        vector = self.embeddings.embed(query); scored=[]
        for chunk in self.db.scalars(select(DocumentChunk)).all():
            embedding = self.db.scalar(select(Embedding).where(Embedding.chunk_id == chunk.id))
            if embedding: scored.append((_cosine(vector, embedding.vector), chunk))
        return [self._result(row, score, "semantic") for score, row in sorted(scored, key=lambda x:x[0], reverse=True)[:top_k]]
    def hybrid(self, query, top_k=10):
        semantic, lexical = self.semantic(query, top_k), self.lexical(query, top_k); merged={}
        for rank, item in enumerate(semantic, 1): merged.setdefault(item["external_record_id"], {**item, "rrf_score":0})["rrf_score"] += 1/(60+rank)
        for rank, item in enumerate(lexical, 1): merged.setdefault(item["external_record_id"], {**item, "rrf_score":0})["rrf_score"] += 1/(60+rank)
        results=sorted(merged.values(), key=lambda x:x["rrf_score"], reverse=True)[:top_k]
        if self.reranker: results = self.reranker(query, results)
        return results
    def _result(self, chunk, score, mode):
        record = self.db.get(ExternalRecord, self.db.get(Document, chunk.document_id).external_record_id)
        return {"evidence_id": chunk.id, "source": record.integration, "external_record_id": record.external_id, "content": chunk.content, "title": (record.record_metadata or {}).get("title"), "timestamp": (record.updated_at or record.created_at).isoformat() if (record.updated_at or record.created_at) else None, "author": (record.record_metadata or {}).get("author"), "source_url": record.source_url, "relevance_score": score, "retrieval_mode": mode, "last_synchronized_at": record.last_synchronized_at.isoformat() if record.last_synchronized_at else None, "metadata": record.record_metadata or {}}


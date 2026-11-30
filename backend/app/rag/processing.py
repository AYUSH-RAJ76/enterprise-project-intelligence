import hashlib, re
from dataclasses import dataclass

@dataclass
class ProcessedChunk:
    index: int
    content: str
    metadata: dict

def normalize_content(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").strip())

def chunk_content(text: str, kind: str, size: int = 900, overlap: int = 120) -> list[ProcessedChunk]:
    text = normalize_content(text); chunks = []
    step = max(1, size - overlap)
    for index, start in enumerate(range(0, len(text), step)):
        content = text[start:start + size]
        if content: chunks.append(ProcessedChunk(index, content, {"kind": kind, "content_hash": hashlib.sha256(content.encode()).hexdigest()}))
    return chunks

def process_record(record: dict) -> list[ProcessedChunk]:
    kind = record.get("type") or record.get("kind") or "external_record"
    content = "\n".join(str(record.get(key) or "") for key in ("title", "subject", "content", "snippet", "description"))
    return chunk_content(content, kind)


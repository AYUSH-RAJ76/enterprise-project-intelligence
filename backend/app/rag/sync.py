import hashlib
from datetime import datetime, timezone
from sqlalchemy import select
from app.models.rag import ExternalRecord, SynchronizationCheckpoint, SynchronizationJob

class SyncWorker:
    def __init__(self, db, integration, registry): self.db, self.integration, self.registry = db, integration, registry
    def upsert(self, item: dict):
        external_id = str(item.get("external_id") or item.get("id")); content = str(item.get("content") or item.get("snippet") or item.get("description") or item.get("title") or ""); digest = hashlib.sha256(content.encode()).hexdigest()
        row = self.db.scalar(select(ExternalRecord).where(ExternalRecord.integration == self.integration, ExternalRecord.external_id == external_id))
        if row and row.content_hash == digest: return False
        if not row: row = ExternalRecord(integration=self.integration, external_id=external_id, content=content, content_hash=digest)
        row.source_url = item.get("source_url") or item.get("permalink"); row.content = content; row.content_hash = digest; row.updated_at = _parse(item.get("updated_at") or item.get("timestamp")); row.last_synchronized_at = datetime.now(timezone.utc); row.record_metadata = item
        self.db.add(row); return True
    async def run(self, tool: str, arguments: dict):
        job = SynchronizationJob(integration=self.integration, status="running", started_at=datetime.now(timezone.utc)); self.db.add(job); self.db.commit()
        try:
            result = await self.registry.execute(tool, arguments); changed = sum(1 for item in result.get("results", []) if self.upsert(item)); job.status, job.records_processed, job.finished_at = "succeeded", changed, datetime.now(timezone.utc)
            checkpoint = self.db.scalar(select(SynchronizationCheckpoint).where(SynchronizationCheckpoint.integration == self.integration)) or SynchronizationCheckpoint(integration=self.integration)
            checkpoint.last_successful_sync = datetime.now(timezone.utc); self.db.add(checkpoint); self.db.commit(); return {"status": job.status, "records_changed": changed}
        except Exception as exc:
            job.status, job.error, job.finished_at = "failed", str(exc), datetime.now(timezone.utc); self.db.commit(); raise

def _parse(value):
    if not value: return None
    try: return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError: return None


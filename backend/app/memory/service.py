import re
from datetime import datetime, timezone, timedelta
from sqlalchemy import or_, select
from app.models.memory import UserMemory, Project, ProjectMemory, ProjectSnapshot

def now(): return datetime.now(timezone.utc)

class MemoryService:
    def __init__(self, db): self.db = db
    def retrieve(self, user_id: str, query: str, project_name: str | None = None, limit: int = 8):
        terms = set(re.findall(r"\w+", query.lower()))
        memories = self.db.scalars(select(UserMemory).where(UserMemory.user_id == user_id, UserMemory.deleted_at.is_(None))).all()
        ranked = sorted(memories, key=lambda m: (len(terms & set(m.content.lower().split())), m.updated_at.timestamp()), reverse=True)[:limit]
        project_items = []
        if project_name:
            project = self.db.scalar(select(Project).where(Project.user_id == user_id, Project.name.ilike(project_name)))
            if project: project_items = self.db.scalars(select(ProjectMemory).where(ProjectMemory.project_id == project.id).order_by(ProjectMemory.observed_at.desc()).limit(limit)).all()
        return [f"User memory: {m.content}" for m in ranked] + [f"Project memory: {m.content}" for m in project_items]
    def remember(self, user_id: str, content: str, key: str | None = None, memory_type: str = "preference", source_reference: str | None = None):
        key = key or content[:200].lower()
        existing = self.db.scalar(select(UserMemory).where(UserMemory.user_id == user_id, UserMemory.memory_key == key, UserMemory.deleted_at.is_(None)))
        if existing: existing.content, existing.updated_at = content, now()
        else: self.db.add(UserMemory(user_id=user_id, memory_key=key, content=content, memory_type=memory_type, source_reference=source_reference))
        self.db.commit(); return existing or self.db.scalar(select(UserMemory).where(UserMemory.user_id == user_id, UserMemory.memory_key == key))
    def forget(self, user_id: str, query: str):
        rows = self.db.scalars(select(UserMemory).where(UserMemory.user_id == user_id, UserMemory.deleted_at.is_(None))).all(); count = 0
        for row in rows:
            if query.lower() in row.content.lower() or query.lower() in row.memory_key.lower(): row.deleted_at = now(); count += 1
        self.db.commit(); return count
    def extract_and_persist(self, user_id: str, query: str, evidence: list[dict]):
        lower = query.lower()
        if lower.startswith("remember that ") or lower.startswith("remember "):
            content = re.sub(r"^remember(?: that)?\s+", "", query, flags=re.I).strip()
            return self.remember(user_id, content)
        return None
    def create_snapshot(self, project_id: str, status: str | None, blockers: list, decisions: list, evidence: list[dict]):
        snapshot = ProjectSnapshot(project_id=project_id, status=status, blockers={"items": blockers}, decisions={"items": decisions}, evidence_references=[x.get("evidence_id") for x in evidence], observed_at=now()); self.db.add(snapshot); self.db.commit(); return snapshot
    def compare_snapshots(self, project_id: str, since: datetime | None = None):
        snapshots = self.db.scalars(select(ProjectSnapshot).where(ProjectSnapshot.project_id == project_id).order_by(ProjectSnapshot.observed_at.desc()).limit(2)).all()
        if since: snapshots = [x for x in snapshots if x.observed_at >= since]
        if len(snapshots) < 2: return {"available": False, "message": "A prior project snapshot is not available."}
        current, previous = snapshots[0], snapshots[1]
        return {"available": True, "current": current, "previous": previous, "changed": current.status != previous.status or current.blockers != previous.blockers or current.decisions != previous.decisions}


from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.memory.service import MemoryService
from app.models.memory import UserMemory, Project, ProjectSnapshot

router = APIRouter(prefix="/api/memory")
class RememberRequest(BaseModel): user_id: str; content: str; key: str | None = None
class ForgetRequest(BaseModel): user_id: str; query: str

@router.get("/user/{user_id}")
def user_memory(user_id: str, db: Session = Depends(get_db)):
    return [{"id": x.id, "content": x.content, "type": x.memory_type, "updated_at": x.updated_at, "source_reference": x.source_reference} for x in db.scalars(select(UserMemory).where(UserMemory.user_id == user_id, UserMemory.deleted_at.is_(None))).all()]

@router.post("/remember")
def remember(request: RememberRequest, db: Session = Depends(get_db)):
    row = MemoryService(db).remember(request.user_id, request.content, request.key); return {"id": row.id, "content": row.content}

@router.post("/forget")
def forget(request: ForgetRequest, db: Session = Depends(get_db)): return {"deleted": MemoryService(db).forget(request.user_id, request.query)}

@router.get("/projects/{project_id}/snapshots")
def snapshots(project_id: str, db: Session = Depends(get_db)):
    return db.scalars(select(ProjectSnapshot).where(ProjectSnapshot.project_id == project_id).order_by(ProjectSnapshot.observed_at.desc())).all()


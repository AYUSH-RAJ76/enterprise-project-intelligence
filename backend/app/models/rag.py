from datetime import datetime, timezone
from uuid import uuid4
from sqlalchemy import DateTime, ForeignKey, Integer, JSON, String, Text, UniqueConstraint, Float
from sqlalchemy.orm import Mapped, mapped_column
from app.database.session import Base
try:
    from pgvector.sqlalchemy import Vector
except ImportError:  # permits lightweight unit tests without pgvector installed
    from sqlalchemy import JSON as Vector

def now(): return datetime.now(timezone.utc)

class ExternalSource(Base):
    __tablename__ = "external_sources"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    integration: Mapped[str] = mapped_column(String(40), index=True)
    name: Mapped[str] = mapped_column(String(255))
    source_url: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    last_synced_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

class ExternalRecord(Base):
    __tablename__ = "external_records"
    __table_args__ = (UniqueConstraint("integration", "external_id", name="uq_external_record"),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    source_id: Mapped[str | None] = mapped_column(ForeignKey("external_sources.id"), nullable=True)
    integration: Mapped[str] = mapped_column(String(40), index=True)
    external_id: Mapped[str] = mapped_column(String(255), index=True)
    source_url: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    content: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    updated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_synchronized_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    content_hash: Mapped[str] = mapped_column(String(64), index=True)
    record_metadata: Mapped[dict | None] = mapped_column("metadata", JSON, nullable=True)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

class Document(Base):
    __tablename__ = "documents"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    external_record_id: Mapped[str] = mapped_column(ForeignKey("external_records.id"), unique=True)
    title: Mapped[str | None] = mapped_column(String(500), nullable=True)
    normalized_content: Mapped[str] = mapped_column(Text)
    document_metadata: Mapped[dict | None] = mapped_column("metadata", JSON, nullable=True)

class DocumentChunk(Base):
    __tablename__ = "document_chunks"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    document_id: Mapped[str] = mapped_column(ForeignKey("documents.id"), index=True)
    chunk_index: Mapped[int] = mapped_column(Integer)
    content: Mapped[str] = mapped_column(Text)
    search_text: Mapped[str] = mapped_column(Text)
    chunk_metadata: Mapped[dict | None] = mapped_column("metadata", JSON, nullable=True)

class Embedding(Base):
    __tablename__ = "embeddings"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    chunk_id: Mapped[str] = mapped_column(ForeignKey("document_chunks.id"), unique=True)
    model: Mapped[str] = mapped_column(String(255))
    vector: Mapped[list] = mapped_column(Vector(384))
    dimensions: Mapped[int] = mapped_column(Integer)

class SynchronizationJob(Base):
    __tablename__ = "synchronization_jobs"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    integration: Mapped[str] = mapped_column(String(40), index=True)
    status: Mapped[str] = mapped_column(String(30), default="pending")
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    records_processed: Mapped[int] = mapped_column(Integer, default=0)
    error: Mapped[str | None] = mapped_column(Text, nullable=True)

class SynchronizationCheckpoint(Base):
    __tablename__ = "synchronization_checkpoints"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    integration: Mapped[str] = mapped_column(String(40), unique=True)
    cursor: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    last_successful_sync: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

class RetrievalMetadata(Base):
    __tablename__ = "retrieval_metadata"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    query: Mapped[str] = mapped_column(Text)
    mode: Mapped[str] = mapped_column(String(30))
    result_count: Mapped[int] = mapped_column(Integer)
    retrieval_metadata: Mapped[dict | None] = mapped_column("metadata", JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


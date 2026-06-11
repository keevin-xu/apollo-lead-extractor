from datetime import datetime
from enum import StrEnum

from sqlalchemy import DateTime, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class SearchJobStatus(StrEnum):
    QUEUED = "queued"
    GENERATING_QUERIES = "generating_queries"
    SEARCHING = "searching"
    ENRICHING = "enriching"
    VALIDATING = "validating"
    DEDUPLICATING = "deduplicating"
    COMPLETED = "completed"
    FAILED = "failed"


class SearchJob(Base):
    __tablename__ = "search_jobs"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    target_role: Mapped[str] = mapped_column(String(255))
    location: Mapped[str | None] = mapped_column(String(255))
    industry: Mapped[list[str]] = mapped_column(JSON, default=list)
    seniority: Mapped[list[str]] = mapped_column(JSON, default=list)
    company_size: Mapped[list[str]] = mapped_column(JSON, default=list)
    specialization: Mapped[str | None] = mapped_column(Text)
    skills_keywords: Mapped[list[str]] = mapped_column(JSON, default=list)
    exclude_keywords: Mapped[list[str]] = mapped_column(JSON, default=list)
    target_leads: Mapped[int] = mapped_column(Integer)
    email_type: Mapped[str] = mapped_column(String(64), default="work")
    minimum_email_status: Mapped[str] = mapped_column(String(64), default="valid")
    status: Mapped[str] = mapped_column(
        String(64), default=SearchJobStatus.QUEUED.value, index=True
    )
    candidates_found: Mapped[int] = mapped_column(Integer, default=0)
    enriched: Mapped[int] = mapped_column(Integer, default=0)
    valid_emails: Mapped[int] = mapped_column(Integer, default=0)
    duplicates_removed: Mapped[int] = mapped_column(Integer, default=0)
    final_leads: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime)
    error_message: Mapped[str | None] = mapped_column(Text)

    user = relationship("User", back_populates="search_jobs")
    generated_queries = relationship("GeneratedQuery", back_populates="job")
    raw_candidates = relationship("RawCandidate", back_populates="job")
    leads = relationship("Lead", back_populates="job")
    exports = relationship("Export", back_populates="job")

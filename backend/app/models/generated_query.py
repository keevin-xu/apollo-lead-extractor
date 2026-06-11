from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, JSON, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class GeneratedQuery(Base):
    __tablename__ = "generated_queries"

    id: Mapped[int] = mapped_column(primary_key=True)
    job_id: Mapped[str] = mapped_column(ForeignKey("search_jobs.id"), index=True)
    titles_json: Mapped[list[str]] = mapped_column(JSON, default=list)
    keywords_json: Mapped[list[str]] = mapped_column(JSON, default=list)
    industries_json: Mapped[list[str]] = mapped_column(JSON, default=list)
    exclude_titles_json: Mapped[list[str]] = mapped_column(JSON, default=list)
    raw_ai_output: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    job = relationship("SearchJob", back_populates="generated_queries")

from uuid import uuid4

from sqlalchemy.orm import Session

from app.models.lead import Lead
from app.models.search_job import SearchJob, SearchJobStatus
from app.schemas.search_jobs import SearchJobCreate, SearchJobProgress, SearchJobStatusResponse


def create_search_job(db: Session, payload: SearchJobCreate) -> SearchJob:
    job = SearchJob(
        id=f"search_{uuid4().hex[:12]}",
        target_role=payload.target_role,
        location=payload.location,
        industry=payload.industry,
        seniority=payload.seniority,
        company_size=payload.company_size,
        specialization=payload.specialization,
        skills_keywords=payload.skills_keywords,
        exclude_keywords=payload.exclude_keywords,
        target_leads=payload.target_leads,
        email_type=payload.email_type,
        minimum_email_status=payload.minimum_email_status,
        status=SearchJobStatus.QUEUED.value,
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


def get_search_job(db: Session, job_id: str) -> SearchJob | None:
    return db.get(SearchJob, job_id)


def get_search_job_leads(db: Session, job_id: str) -> list[Lead]:
    return db.query(Lead).filter(Lead.job_id == job_id).order_by(Lead.created_at).all()


def to_status_response(job: SearchJob) -> SearchJobStatusResponse:
    return SearchJobStatusResponse(
        job_id=job.id,
        status=SearchJobStatus(job.status),
        progress=SearchJobProgress(
            candidates_found=job.candidates_found,
            enriched=job.enriched,
            valid_emails=job.valid_emails,
            duplicates_removed=job.duplicates_removed,
            final_leads=job.final_leads,
        ),
        error_message=job.error_message,
    )

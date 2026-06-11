from datetime import datetime
from typing import Protocol

from sqlalchemy.orm import Session

from app.models.generated_query import GeneratedQuery
from app.models.lead import Lead
from app.models.raw_candidate import RawCandidate
from app.models.search_job import SearchJob, SearchJobStatus
from app.services.apollo import ApolloClient
from app.services.candidate_search import search_and_save_candidates
from app.services.enrichment import enrich_and_save_leads
from app.services.query_generation import QueryGenerator
from app.services.search_jobs import get_search_job


class QueryGeneratorProtocol(Protocol):
    def generate_and_save(self, db: Session, job: SearchJob) -> GeneratedQuery:
        ...


def run_search_pipeline(
    db: Session,
    job_id: str,
    query_generator: QueryGeneratorProtocol | None = None,
    apollo_client: ApolloClient | None = None,
) -> SearchJob:
    job = get_search_job(db, job_id)
    if job is None:
        raise ValueError(f"Search job not found: {job_id}")

    query_generator = query_generator or QueryGenerator()
    apollo_client = apollo_client or ApolloClient()

    try:
        _set_status(db, job, SearchJobStatus.GENERATING_QUERIES)
        generated_query = query_generator.generate_and_save(db, job)

        _set_status(db, job, SearchJobStatus.SEARCHING)
        candidates = search_and_save_candidates(
            db,
            job,
            generated_query,
            apollo_client=apollo_client,
        )

        _set_status(db, job, SearchJobStatus.ENRICHING)
        enrich_and_save_leads(
            db,
            job,
            candidates=candidates,
            apollo_client=apollo_client,
        )

        _set_status(db, job, SearchJobStatus.COMPLETED)
        job.completed_at = datetime.utcnow()
        job.error_message = None
        db.commit()
        db.refresh(job)
        return job
    except Exception as exc:
        db.rollback()
        job = get_search_job(db, job_id)
        if job is not None:
            job.status = SearchJobStatus.FAILED.value
            job.error_message = str(exc)
            job.completed_at = datetime.utcnow()
            db.commit()
            db.refresh(job)
            return job
        raise


def _set_status(db: Session, job: SearchJob, status: SearchJobStatus) -> None:
    job.status = status.value
    db.commit()
    db.refresh(job)


def get_pipeline_outputs(
    db: Session, job_id: str
) -> tuple[list[GeneratedQuery], list[RawCandidate], list[Lead]]:
    generated_queries = (
        db.query(GeneratedQuery)
        .filter(GeneratedQuery.job_id == job_id)
        .order_by(GeneratedQuery.created_at)
        .all()
    )
    candidates = (
        db.query(RawCandidate)
        .filter(RawCandidate.job_id == job_id)
        .order_by(RawCandidate.created_at)
        .all()
    )
    leads = (
        db.query(Lead)
        .filter(Lead.job_id == job_id)
        .order_by(Lead.created_at)
        .all()
    )
    return generated_queries, candidates, leads

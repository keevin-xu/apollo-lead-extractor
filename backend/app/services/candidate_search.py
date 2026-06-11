from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.generated_query import GeneratedQuery
from app.models.raw_candidate import RawCandidate
from app.models.search_job import SearchJob
from app.services.apollo import ApolloClient, ApolloSearchCandidate


def search_and_save_candidates(
    db: Session,
    job: SearchJob,
    generated_query: GeneratedQuery,
    apollo_client: ApolloClient | None = None,
) -> list[RawCandidate]:
    client = apollo_client or ApolloClient()
    candidates = client.search_people(
        job=job,
        titles=generated_query.titles_json,
        keywords=generated_query.keywords_json,
    )

    saved_candidates: list[RawCandidate] = []
    for candidate in candidates[: settings.max_candidates_per_job]:
        raw_candidate = _to_raw_candidate(job.id, candidate)
        db.add(raw_candidate)
        saved_candidates.append(raw_candidate)

    job.candidates_found = len(saved_candidates)
    db.commit()

    for candidate in saved_candidates:
        db.refresh(candidate)

    return saved_candidates


def _to_raw_candidate(job_id: str, candidate: ApolloSearchCandidate) -> RawCandidate:
    return RawCandidate(
        job_id=job_id,
        apollo_person_id=candidate.apollo_person_id,
        name=candidate.name,
        title=candidate.title,
        company=candidate.company,
        company_domain=candidate.company_domain,
        location=candidate.location,
        linkedin_url=candidate.linkedin_url,
        raw_json=candidate.raw_json,
    )

from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.lead import Lead
from app.models.raw_candidate import RawCandidate
from app.models.search_job import SearchJob
from app.services.apollo import ApolloClient, ApolloEnrichedPerson
from app.services.deduplication import deduplicate_lead_models
from app.services.filtering import filter_leads_for_job


def enrich_and_save_leads(
    db: Session,
    job: SearchJob,
    candidates: list[RawCandidate] | None = None,
    apollo_client: ApolloClient | None = None,
) -> list[Lead]:
    candidates_to_enrich = candidates or _get_candidates_for_job(db, job.id)
    candidates_to_enrich = candidates_to_enrich[: settings.max_enrichments_per_job]

    client = apollo_client or ApolloClient()
    enriched_people = client.enrich_people(candidates_to_enrich)
    proposed_leads = [_to_lead(job.id, person) for person in enriched_people]
    filtered_leads = filter_leads_for_job(job, proposed_leads)
    final_leads, duplicates_removed = deduplicate_lead_models(filtered_leads)

    for lead in final_leads:
        db.add(lead)

    job.enriched = len(enriched_people)
    job.valid_emails = len(filtered_leads)
    job.duplicates_removed = duplicates_removed
    job.final_leads = len(final_leads)
    db.commit()

    for lead in final_leads:
        db.refresh(lead)

    return final_leads


def _get_candidates_for_job(db: Session, job_id: str) -> list[RawCandidate]:
    return (
        db.query(RawCandidate)
        .filter(RawCandidate.job_id == job_id)
        .order_by(RawCandidate.created_at)
        .all()
    )


def _to_lead(job_id: str, person: ApolloEnrichedPerson) -> Lead:
    return Lead(
        job_id=job_id,
        apollo_person_id=person.apollo_person_id,
        name=person.name,
        title=person.title,
        company=person.company,
        company_domain=person.company_domain,
        location=person.location,
        linkedin_url=person.linkedin_url,
        email=person.email,
        email_status=person.email_status,
        source="apollo",
        raw_json=person.raw_json,
    )

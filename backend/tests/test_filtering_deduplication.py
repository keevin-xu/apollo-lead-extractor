from app.models.lead import Lead
from app.models.search_job import SearchJob
from app.services.deduplication import deduplicate_lead_models
from app.services.filtering import filter_leads_for_job


def test_filtering_removes_generic_and_personal_emails_for_work_search():
    job = SearchJob(
        id="search_test",
        target_role="Engineer",
        email_type="work",
        minimum_email_status="valid",
        target_leads=10,
    )
    leads = [
        Lead(
            job_id=job.id,
            email="jane@acme.com",
            email_status="verified",
            company_domain="acme.com",
        ),
        Lead(
            job_id=job.id,
            email="sales@acme.com",
            email_status="verified",
            company_domain="acme.com",
        ),
        Lead(
            job_id=job.id,
            email="jane@gmail.com",
            email_status="verified",
            company_domain="acme.com",
        ),
    ]

    filtered = filter_leads_for_job(job, leads)

    assert [lead.email for lead in filtered] == ["jane@acme.com"]


def test_deduplication_prefers_apollo_id_email_linkedin_name_company():
    leads = [
        Lead(job_id="j", apollo_person_id="p1", email="a@example.com"),
        Lead(job_id="j", apollo_person_id="p1", email="b@example.com"),
        Lead(job_id="j", email="c@example.com"),
        Lead(job_id="j", email="c@example.com"),
        Lead(job_id="j", name="Jane Doe", company="Acme"),
        Lead(job_id="j", name="Jane Doe", company="Acme"),
    ]

    deduped, duplicates_removed = deduplicate_lead_models(leads)

    assert len(deduped) == 3
    assert duplicates_removed == 3

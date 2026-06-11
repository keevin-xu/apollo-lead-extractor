from app.models.search_job import SearchJobStatus
from app.schemas.search_jobs import SearchJobCreate
from app.services.pipeline import get_pipeline_outputs, run_search_pipeline
from app.services.search_jobs import create_search_job
from tests.fakes import BrokenQueryGenerator, FakeApolloClient, FakeQueryGenerator


def test_pipeline_completes_with_fakes(db_session):
    job = create_search_job(
        db_session,
        SearchJobCreate(
            target_role="Infrastructure developer",
            location="United States",
            industry=["cloud"],
            skills_keywords=["Kubernetes"],
            target_leads=5,
        ),
    )

    completed_job = run_search_pipeline(
        db_session,
        job.id,
        query_generator=FakeQueryGenerator(),
        apollo_client=FakeApolloClient(),
    )
    generated_queries, candidates, leads = get_pipeline_outputs(db_session, job.id)

    assert completed_job.status == SearchJobStatus.COMPLETED.value
    assert completed_job.candidates_found == 2
    assert completed_job.enriched == 2
    assert completed_job.valid_emails == 1
    assert completed_job.final_leads == 1
    assert len(generated_queries) == 1
    assert len(candidates) == 2
    assert len(leads) == 1
    assert leads[0].email == "jane@acmecloud.com"


def test_pipeline_marks_job_failed_on_exception(db_session):
    job = create_search_job(db_session, SearchJobCreate(target_role="Engineer"))

    failed_job = run_search_pipeline(
        db_session,
        job.id,
        query_generator=BrokenQueryGenerator(),
        apollo_client=FakeApolloClient(),
    )

    assert failed_job.status == SearchJobStatus.FAILED.value
    assert failed_job.error_message == "mock failure"

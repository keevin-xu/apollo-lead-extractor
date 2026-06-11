from app.db.session import SessionLocal
from app.services.pipeline import run_search_pipeline
from app.workers.celery_app import celery_app


@celery_app.task(name="search_jobs.run_pipeline", autoretry_for=(Exception,), retry_backoff=True, max_retries=2)
def run_search_pipeline_task(job_id: str) -> str:
    db = SessionLocal()
    try:
        job = run_search_pipeline(db, job_id)
        return job.status
    finally:
        db.close()

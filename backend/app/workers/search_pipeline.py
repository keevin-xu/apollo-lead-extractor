from app.db.session import SessionLocal
from app.services.pipeline import run_search_pipeline as run_pipeline


def run_search_pipeline(job_id: str) -> None:
    db = SessionLocal()
    try:
        run_pipeline(db, job_id)
    finally:
        db.close()

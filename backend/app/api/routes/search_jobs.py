from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.leads import LeadsResponse
from app.schemas.search_jobs import SearchJobCreate, SearchJobResponse, SearchJobStatusResponse
from app.services.export import csv_filename, leads_to_csv
from app.services.job_queue import enqueue_search_pipeline
from app.services.search_jobs import (
    create_search_job as create_search_job_record,
    get_search_job as get_search_job_record,
    get_search_job_leads,
    to_status_response,
)

router = APIRouter()


@router.post("", response_model=SearchJobResponse)
def create_search_job(
    payload: SearchJobCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
) -> SearchJobResponse:
    job = create_search_job_record(db, payload)
    enqueue_search_pipeline(job.id, background_tasks)
    return SearchJobResponse(job_id=job.id, status=job.status)


@router.get("/{job_id}", response_model=SearchJobStatusResponse)
def get_search_job(
    job_id: str, db: Session = Depends(get_db)
) -> SearchJobStatusResponse:
    job = get_search_job_record(db, job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Search job not found")
    return to_status_response(job)


@router.get("/{job_id}/leads", response_model=LeadsResponse)
def get_leads(job_id: str, db: Session = Depends(get_db)) -> LeadsResponse:
    job = get_search_job_record(db, job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Search job not found")
    return LeadsResponse(job_id=job.id, leads=get_search_job_leads(db, job.id))


@router.get("/{job_id}/export.csv")
def export_csv(job_id: str, db: Session = Depends(get_db)) -> Response:
    job = get_search_job_record(db, job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Search job not found")

    csv_content = leads_to_csv(get_search_job_leads(db, job.id))
    filename = csv_filename(job.id)
    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )

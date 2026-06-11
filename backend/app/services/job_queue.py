from fastapi import BackgroundTasks

from app.core.config import settings
from app.workers.search_pipeline import run_search_pipeline


def enqueue_search_pipeline(job_id: str, background_tasks: BackgroundTasks | None = None) -> None:
    if settings.has_redis:
        from app.workers.tasks import run_search_pipeline_task

        run_search_pipeline_task.delay(job_id)
        return

    if background_tasks is None:
        run_search_pipeline(job_id)
        return

    background_tasks.add_task(run_search_pipeline, job_id)

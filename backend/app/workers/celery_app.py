from celery import Celery

from app.core.config import settings

if not settings.redis_url:
    raise RuntimeError("REDIS_URL is required to start the Celery worker.")

celery_app = Celery(
    "apollo_searcher",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["app.workers.tasks"],
)

celery_app.conf.update(
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
)

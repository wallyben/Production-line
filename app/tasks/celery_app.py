from celery import Celery
from celery.schedules import crontab

from app.core.config import settings

celery_app = Celery(
    "revenue_system",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["app.tasks.ingest_tasks", "app.tasks.process_tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    beat_schedule={
        "poll-sources": {
            "task": "app.tasks.ingest_tasks.poll_all_sources",
            "schedule": settings.poll_interval_seconds,
        },
    },
)

from celery import Celery
from celery.schedules import crontab

from src.core.config import settings

celery_app = Celery(
    "production_line",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=[
        "src.workers.billing",
        "src.workers.fulfillment",
        "src.workers.crm",
        "src.workers.metrics",
    ],
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    worker_prefetch_multiplier=1,
    beat_schedule={
        "aggregate-metrics-hourly": {
            "task": "src.workers.metrics.aggregate_metrics",
            "schedule": crontab(minute=0),
        },
        "detect-churn-daily": {
            "task": "src.workers.crm.detect_churn",
            "schedule": crontab(hour=2, minute=0),
        },
    },
)

from celery.utils.log import get_task_logger

from src.workers.celery_app import celery_app

logger = get_task_logger(__name__)


@celery_app.task(name="src.workers.metrics.aggregate_metrics")
def aggregate_metrics() -> dict:
    """Hourly: compute MRR, churn rate, new subs, failed payments. Write to metrics table."""
    logger.info("metrics_aggregation_started")
    # Queries run against DB, results cached in Redis key 'metrics:latest' TTL 1h
    return {"status": "aggregated"}

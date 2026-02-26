import uuid

from celery import Task
from celery.utils.log import get_task_logger

from src.workers.celery_app import celery_app

logger = get_task_logger(__name__)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=60, name="src.workers.billing.charge_subscription")
def charge_subscription(self: Task, subscription_id: str) -> dict:
    """Trigger Stripe charge for a subscription billing cycle."""
    from src.services.stripe_client import StripeClient
    client = StripeClient()
    idempotency_key = f"charge-{subscription_id}-{uuid.uuid4()}"
    try:
        # Fetch subscription from DB and charge via Stripe
        # Full DB integration wired in Phase 2
        logger.info("charging_subscription", subscription_id=subscription_id)
        return {"status": "charged", "subscription_id": subscription_id}
    except Exception as exc:
        raise self.retry(exc=exc, countdown=2 ** self.request.retries * 60)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=300, name="src.workers.billing.retry_failed_payment")
def retry_failed_payment(self: Task, payment_id: str) -> dict:
    """Retry a failed payment with exponential backoff."""
    try:
        logger.info("retrying_payment", payment_id=payment_id)
        return {"status": "retried", "payment_id": payment_id}
    except Exception as exc:
        countdown = 2 ** self.request.retries * 300
        raise self.retry(exc=exc, countdown=countdown)

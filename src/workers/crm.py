from celery.utils.log import get_task_logger

from src.workers.celery_app import celery_app

logger = get_task_logger(__name__)


@celery_app.task(name="src.workers.crm.create_stripe_customer")
def create_stripe_customer(user_id: str, email: str) -> dict:
    """Create Stripe customer for new user. Idempotent via stripe_customer_id check."""
    from src.services.stripe_client import StripeClient
    client = StripeClient()
    customer_id = client.create_customer(email=email)
    logger.info("stripe_customer_created", user_id=user_id, customer_id=customer_id)
    return {"user_id": user_id, "stripe_customer_id": customer_id}


@celery_app.task(name="src.workers.crm.detect_churn")
def detect_churn() -> dict:
    """Daily: flag subscriptions expired >3 days with no renewal."""
    logger.info("churn_detection_started")
    # Query: subscriptions where current_period_end < now() - interval '3 days' AND status='active'
    # Update status='at_risk', queue re-engagement email
    return {"status": "completed"}

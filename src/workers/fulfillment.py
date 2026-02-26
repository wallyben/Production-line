from celery import Task
from celery.utils.log import get_task_logger

from src.workers.celery_app import celery_app

logger = get_task_logger(__name__)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=60, name="src.workers.fulfillment.deliver_product")
def deliver_product(self: Task, user_id: str, product_slug: str) -> dict:
    """Deliver product to user via email + signed download URL."""
    from src.services.email_client import EmailClient
    from src.services.storage_client import StorageClient
    from src.core.config import settings

    try:
        storage = StorageClient()
        email = EmailClient()
        signed_url = storage.generate_signed_url(f"products/{product_slug}/download.zip")
        email.send_transactional(
            to_email=user_id,  # resolved to email in full implementation
            template_id=settings.email_template_product_delivery,
            dynamic_data={"download_url": signed_url, "product_slug": product_slug},
        )
        logger.info("product_delivered", user_id=user_id, product_slug=product_slug)
        return {"status": "delivered", "user_id": user_id, "product_slug": product_slug}
    except Exception as exc:
        raise self.retry(exc=exc, countdown=2 ** self.request.retries * 60)

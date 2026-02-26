import redis
from fastapi import APIRouter, Depends, Header, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies import get_db
from src.core.config import settings
from src.models.subscription import Subscription

router = APIRouter()

_redis = redis.from_url(settings.redis_url)
PROCESSED_EVENT_TTL = 86400  # 24h replay protection


@router.post("/stripe")
async def stripe_webhook(
    request: Request,
    stripe_signature: str = Header(..., alias="stripe-signature"),
    db: AsyncSession = Depends(get_db),
) -> dict:
    from src.services.stripe_client import StripeClient

    payload = await request.body()
    try:
        event = StripeClient().construct_webhook_event(payload, stripe_signature)
    except Exception:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid signature")

    # Replay protection
    event_key = f"stripe_event:{event.id}"
    if _redis.exists(event_key):
        return {"status": "duplicate"}
    _redis.setex(event_key, PROCESSED_EVENT_TTL, "1")

    event_type: str = event["type"]
    data = event["data"]["object"]

    if event_type == "invoice.payment_succeeded":
        await _handle_payment_succeeded(data, db)
    elif event_type == "invoice.payment_failed":
        await _handle_payment_failed(data, db)
    elif event_type == "customer.subscription.deleted":
        await _handle_subscription_deleted(data, db)

    return {"status": "processed"}


async def _handle_payment_succeeded(data: dict, db: AsyncSession) -> None:
    stripe_sub_id = data.get("subscription")
    if not stripe_sub_id:
        return
    result = await db.execute(
        select(Subscription).where(Subscription.stripe_subscription_id == stripe_sub_id)
    )
    sub = result.scalar_one_or_none()
    if sub:
        sub.status = "active"
        await db.commit()
        from src.workers.fulfillment import deliver_product
        deliver_product.delay(str(sub.user_id), "default")


async def _handle_payment_failed(data: dict, db: AsyncSession) -> None:
    stripe_sub_id = data.get("subscription")
    if not stripe_sub_id:
        return
    result = await db.execute(
        select(Subscription).where(Subscription.stripe_subscription_id == stripe_sub_id)
    )
    sub = result.scalar_one_or_none()
    if sub:
        sub.status = "past_due"
        await db.commit()
        from src.workers.billing import retry_failed_payment
        retry_failed_payment.delay(str(sub.id))


async def _handle_subscription_deleted(data: dict, db: AsyncSession) -> None:
    stripe_sub_id = data.get("id")
    if not stripe_sub_id:
        return
    result = await db.execute(
        select(Subscription).where(Subscription.stripe_subscription_id == stripe_sub_id)
    )
    sub = result.scalar_one_or_none()
    if sub:
        sub.status = "cancelled"
        await db.commit()

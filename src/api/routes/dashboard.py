import json

import redis
from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies import get_current_user, get_db
from src.core.config import settings
from src.models.payment import Payment
from src.models.subscription import Subscription
from src.models.user import User

router = APIRouter()
_redis = redis.from_url(settings.redis_url)
CACHE_TTL = 300  # 5 min


@router.get("/metrics")
async def get_metrics(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    cached = _redis.get("metrics:latest")
    if cached:
        return json.loads(cached)

    active_subs = await db.scalar(
        select(func.count(Subscription.id)).where(Subscription.status == "active")
    )
    total_revenue = await db.scalar(
        select(func.sum(Payment.amount_cents)).where(Payment.status == "succeeded")
    )
    failed_payments = await db.scalar(
        select(func.count(Payment.id)).where(Payment.status == "failed")
    )

    result = {
        "active_subscriptions": active_subs or 0,
        "total_revenue_cents": int(total_revenue or 0),
        "failed_payments": failed_payments or 0,
    }
    _redis.setex("metrics:latest", CACHE_TTL, json.dumps(result))
    return result

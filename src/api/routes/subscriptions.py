import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies import get_current_user, get_db
from src.models.subscription import Subscription
from src.models.user import User

router = APIRouter()


class SubscriptionCreate(BaseModel):
    plan: str


class SubscriptionResponse(BaseModel):
    id: uuid.UUID
    plan: str
    status: str

    model_config = {"from_attributes": True}


@router.post("", response_model=SubscriptionResponse, status_code=status.HTTP_201_CREATED)
async def create_subscription(
    body: SubscriptionCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> Subscription:
    sub = Subscription(user_id=current_user.id, plan=body.plan, status="pending")
    db.add(sub)
    await db.commit()
    await db.refresh(sub)

    from src.workers.crm import create_stripe_customer
    if not current_user.stripe_customer_id:
        create_stripe_customer.delay(str(current_user.id), current_user.email)

    return sub


@router.get("", response_model=list[SubscriptionResponse])
async def list_subscriptions(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[Subscription]:
    result = await db.execute(
        select(Subscription).where(Subscription.user_id == current_user.id)
    )
    return list(result.scalars().all())


@router.delete("/{subscription_id}", status_code=status.HTTP_204_NO_CONTENT)
async def cancel_subscription(
    subscription_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> None:
    result = await db.execute(
        select(Subscription).where(
            Subscription.id == subscription_id, Subscription.user_id == current_user.id
        )
    )
    sub = result.scalar_one_or_none()
    if not sub:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Subscription not found")

    if sub.stripe_subscription_id:
        from src.services.stripe_client import StripeClient
        StripeClient().cancel_subscription(sub.stripe_subscription_id)

    sub.status = "cancelled"
    await db.commit()

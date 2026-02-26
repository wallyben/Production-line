from decimal import Decimal

from fastapi import APIRouter, Depends, Security
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import require_api_key
from app.models.ledger_entry import LedgerEntry

router = APIRouter(dependencies=[Security(require_api_key)])


@router.get("/revenue/total")
async def get_total_revenue(
    currency: str = "USD",
    db: AsyncSession = Depends(get_db),
) -> dict:
    result = await db.execute(
        select(func.sum(LedgerEntry.amount)).where(LedgerEntry.currency == currency)
    )
    total: Decimal = result.scalar() or Decimal("0")
    return {"currency": currency, "total": str(total)}


@router.get("/revenue/entries")
async def list_entries(
    limit: int = 50,
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
) -> dict:
    result = await db.execute(
        select(LedgerEntry).order_by(LedgerEntry.created_at.desc()).limit(limit).offset(offset)
    )
    entries = result.scalars().all()
    return {
        "entries": [
            {
                "id": str(e.id),
                "event_type": e.event_type,
                "amount": str(e.amount),
                "currency": e.currency,
                "rule_applied": e.rule_applied,
                "created_at": e.created_at.isoformat(),
            }
            for e in entries
        ]
    }

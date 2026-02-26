import uuid
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ledger_entry import LedgerEntry


async def append_ledger(
    db: AsyncSession,
    processed_record_id: uuid.UUID,
    event_type: str,
    amount: Decimal,
    currency: str,
    rule_applied: str,
) -> LedgerEntry:
    entry = LedgerEntry(
        processed_record_id=processed_record_id,
        event_type=event_type,
        amount=amount,
        currency=currency,
        rule_applied=rule_applied,
    )
    db.add(entry)
    await db.commit()
    await db.refresh(entry)
    return entry

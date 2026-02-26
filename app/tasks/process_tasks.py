import asyncio

from sqlalchemy import select

from app.core.database import AsyncSessionLocal
from app.models.raw_record import RawRecord
from app.models.processed_record import ProcessedRecord
from app.processing.pipeline import process_raw_record
from app.revenue.calculator import calculate_revenue
from app.revenue.ledger import append_ledger
from app.revenue.rules import load_rules
from app.tasks.celery_app import celery_app


@celery_app.task(name="app.tasks.process_tasks.process_pending_records", bind=True, max_retries=3)
def process_pending_records(self) -> dict:  # type: ignore[type-arg]
    async def _run() -> int:
        async with AsyncSessionLocal() as db:
            result = await db.execute(select(RawRecord).limit(500))
            raws = result.scalars().all()
            rules = load_rules()
            processed = 0
            for raw in raws:
                record: ProcessedRecord | None = await process_raw_record(raw, db)
                if record:
                    revenue, rule = calculate_revenue(
                        record.amount, record.currency, record.metadata, rules
                    )
                    await append_ledger(
                        db,
                        processed_record_id=record.id,
                        event_type="revenue",
                        amount=revenue,
                        currency=record.currency,
                        rule_applied=rule,
                    )
                    processed += 1
            return processed

    count = asyncio.get_event_loop().run_until_complete(_run())
    return {"processed": count}

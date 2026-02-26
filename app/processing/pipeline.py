from typing import Any

from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import logger
from app.models.processed_record import ProcessedRecord
from app.models.raw_record import RawRecord
from app.processing.dedup import is_duplicate
from app.processing.transforms import TRANSFORM_CHAIN
from app.processing.validators import ValidatedRecord


async def process_raw_record(raw: RawRecord, db: AsyncSession) -> ProcessedRecord | None:
    data: dict[str, Any] = {
        "source": raw.source,
        "source_id": raw.source_id,
        **raw.payload,
    }

    for transform in TRANSFORM_CHAIN:
        data = transform(data)

    try:
        validated = ValidatedRecord(**data)
    except ValidationError as exc:
        logger.warning("validation_failed", source_id=raw.source_id, errors=exc.errors())
        return None

    if await is_duplicate(validated.source, validated.source_id):
        logger.debug("duplicate_skipped", source_id=validated.source_id)
        return None

    record = ProcessedRecord(
        raw_record_id=raw.id,
        source=validated.source,
        source_id=validated.source_id,
        amount=validated.amount,
        currency=validated.currency,
        metadata=validated.metadata,
    )
    db.add(record)
    await db.commit()
    return record

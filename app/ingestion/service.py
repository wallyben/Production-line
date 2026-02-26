from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import logger
from app.ingestion.adapters.http_adapter import SourceAdapter
from app.models.raw_record import RawRecord


class IngestionService:
    def __init__(self, adapter: SourceAdapter, db: AsyncSession) -> None:
        self.adapter = adapter
        self.db = db

    async def ingest(self) -> int:
        records: list[dict[str, Any]] = await self.adapter.fetch()
        if not records:
            return 0

        rows = [
            RawRecord(
                source=self.adapter.source_name,
                source_id=self.adapter.extract_id(r),
                payload=r,
            )
            for r in records
        ]
        self.db.add_all(rows)
        await self.db.commit()
        logger.info("ingestion_complete", source=self.adapter.source_name, count=len(rows))
        return len(rows)

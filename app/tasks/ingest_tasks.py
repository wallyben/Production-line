import asyncio

from app.core.database import AsyncSessionLocal
from app.ingestion.adapters.http_adapter import HttpPollingAdapter
from app.ingestion.service import IngestionService
from app.tasks.celery_app import celery_app
from app.tasks.process_tasks import process_pending_records


@celery_app.task(name="app.tasks.ingest_tasks.poll_all_sources", bind=True, max_retries=3)
def poll_all_sources(self) -> dict:  # type: ignore[type-arg]
    from app.core.config import settings
    from pathlib import Path
    import yaml

    sources_path = Path("config/sources.yaml")
    with open(sources_path) as f:
        config = yaml.safe_load(f)

    total = 0
    for src in config.get("sources", []):
        adapter = HttpPollingAdapter(url=src["url"], source_name=src["name"])

        async def _ingest() -> int:
            async with AsyncSessionLocal() as db:
                svc = IngestionService(adapter, db)
                return await svc.ingest()

        count = asyncio.get_event_loop().run_until_complete(_ingest())
        total += count

    process_pending_records.delay()
    return {"ingested": total}

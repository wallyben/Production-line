from typing import Any

import httpx

from app.core.config import settings
from app.core.logging import logger


async def send_webhook(payload: dict[str, Any]) -> bool:
    if not settings.webhook_url:
        return False
    async with httpx.AsyncClient(timeout=10) as client:
        try:
            resp = await client.post(settings.webhook_url, json=payload)
            resp.raise_for_status()
            return True
        except httpx.HTTPError as exc:
            logger.error("webhook_failed", error=str(exc))
            return False

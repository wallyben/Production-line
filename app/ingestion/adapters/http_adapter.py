from abc import ABC, abstractmethod
from typing import Any

import httpx

from app.core.logging import logger


class SourceAdapter(ABC):
    source_name: str

    @abstractmethod
    async def fetch(self) -> list[dict[str, Any]]:
        """Return list of raw records from source."""
        ...

    @abstractmethod
    def extract_id(self, record: dict[str, Any]) -> str:
        """Return stable unique ID for dedup."""
        ...


class HttpPollingAdapter(SourceAdapter):
    def __init__(self, url: str, source_name: str, headers: dict[str, str] | None = None) -> None:
        self.url = url
        self.source_name = source_name
        self.headers = headers or {}

    async def fetch(self) -> list[dict[str, Any]]:
        async with httpx.AsyncClient(timeout=30) as client:
            try:
                resp = await client.get(self.url, headers=self.headers)
                resp.raise_for_status()
                return resp.json() if isinstance(resp.json(), list) else [resp.json()]
            except httpx.HTTPError as exc:
                logger.error("http_adapter_fetch_failed", url=self.url, error=str(exc))
                return []

    def extract_id(self, record: dict[str, Any]) -> str:
        return str(record.get("id", record.get("_id", "")))

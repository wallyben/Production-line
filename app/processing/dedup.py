import redis.asyncio as aioredis

from app.core.config import settings

_redis: aioredis.Redis | None = None


def _get_redis() -> aioredis.Redis:
    global _redis
    if _redis is None:
        _redis = aioredis.from_url(settings.redis_url, decode_responses=True)
    return _redis


async def is_duplicate(source: str, source_id: str, ttl_seconds: int = 86400) -> bool:
    key = f"dedup:{source}:{source_id}"
    r = _get_redis()
    result = await r.set(key, "1", ex=ttl_seconds, nx=True)
    return result is None  # None = key existed → duplicate

import pytest
from unittest.mock import AsyncMock, patch


@pytest.mark.asyncio
async def test_first_seen_not_duplicate():
    mock_redis = AsyncMock()
    mock_redis.set.return_value = True  # nx=True succeeded → new key
    with patch("app.processing.dedup._get_redis", return_value=mock_redis):
        from app.processing.dedup import is_duplicate
        result = await is_duplicate("src", "id1")
    assert result is False


@pytest.mark.asyncio
async def test_second_seen_is_duplicate():
    mock_redis = AsyncMock()
    mock_redis.set.return_value = None  # nx=True failed → key existed
    with patch("app.processing.dedup._get_redis", return_value=mock_redis):
        from app.processing.dedup import is_duplicate
        result = await is_duplicate("src", "id1")
    assert result is True

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_health_returns_200(client: AsyncClient):
    resp = await client.get("/api/v1/health")
    assert resp.status_code == 200
    data = resp.json()
    assert "status" in data


@pytest.mark.asyncio
async def test_revenue_total_requires_auth(client: AsyncClient):
    resp = await client.get("/api/v1/revenue/total")
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_revenue_total_with_valid_key(client: AsyncClient):
    resp = await client.get(
        "/api/v1/revenue/total",
        headers={"X-API-Key": "CHANGE_ME"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "total" in data
    assert "currency" in data


@pytest.mark.asyncio
async def test_revenue_entries_with_valid_key(client: AsyncClient):
    resp = await client.get(
        "/api/v1/revenue/entries",
        headers={"X-API-Key": "CHANGE_ME"},
    )
    assert resp.status_code == 200
    assert "entries" in resp.json()

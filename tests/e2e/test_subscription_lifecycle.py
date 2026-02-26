"""
E2E: Full subscription lifecycle test against staging.
Requires: STAGING_URL, STRIPE_TEST_CARD env vars.
Run: pytest tests/e2e/ --staging
"""
import os

import pytest


@pytest.mark.skipif(not os.getenv("STAGING_URL"), reason="No STAGING_URL set")
@pytest.mark.asyncio
async def test_full_lifecycle():
    import httpx

    base = os.environ["STAGING_URL"]
    async with httpx.AsyncClient() as c:
        # 1. Health check
        r = await c.get(f"{base}/health")
        assert r.status_code == 200

        # 2. Login
        r = await c.post(f"{base}/auth/token", json={"email": "admin@example.com", "password": "changeme"})
        assert r.status_code == 200
        token = r.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # 3. Create subscription
        r = await c.post(f"{base}/subscriptions", json={"plan": "monthly"}, headers=headers)
        assert r.status_code == 201
        sub_id = r.json()["id"]

        # 4. List subscriptions
        r = await c.get(f"{base}/subscriptions", headers=headers)
        assert any(s["id"] == sub_id for s in r.json())

        # 5. Cancel subscription
        r = await c.delete(f"{base}/subscriptions/{sub_id}", headers=headers)
        assert r.status_code == 204

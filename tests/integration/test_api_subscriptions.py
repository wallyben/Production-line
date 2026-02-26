import pytest

from src.core.security import create_token, hash_password
from src.models.user import User


@pytest.fixture
async def auth_user(db):
    user = User(
        email="sub_test@example.com",
        hashed_password=hash_password("pass"),
        status="active",
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


@pytest.fixture
def auth_headers(auth_user):
    token = create_token(str(auth_user.id))
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.asyncio
async def test_create_subscription(client, auth_headers, mocker):
    mocker.patch("src.workers.crm.create_stripe_customer.delay")
    response = await client.post("/subscriptions", json={"plan": "monthly"}, headers=auth_headers)
    assert response.status_code == 201
    data = response.json()
    assert data["plan"] == "monthly"
    assert data["status"] == "pending"


@pytest.mark.asyncio
async def test_list_subscriptions(client, auth_headers):
    response = await client.get("/subscriptions", headers=auth_headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)


@pytest.mark.asyncio
async def test_unauthenticated_returns_403(client):
    response = await client.get("/subscriptions")
    assert response.status_code in (401, 403)

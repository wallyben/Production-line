import json

import pytest


@pytest.mark.asyncio
async def test_webhook_rejects_invalid_signature(client, mocker):
    mocker.patch(
        "src.api.routes.webhooks.StripeClient.construct_webhook_event",
        side_effect=Exception("bad sig"),
    )
    response = await client.post(
        "/webhooks/stripe",
        content=b'{"type":"test"}',
        headers={"stripe-signature": "invalid"},
    )
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_webhook_rejects_duplicate_events(client, mocker):
    mock_event = {"id": "evt_dup123", "type": "invoice.payment_succeeded", "data": {"object": {}}}
    mocker.patch(
        "src.api.routes.webhooks.StripeClient.construct_webhook_event",
        return_value=mock_event,
    )
    mocker.patch("src.api.routes.webhooks._redis.exists", return_value=True)

    response = await client.post(
        "/webhooks/stripe",
        content=json.dumps(mock_event).encode(),
        headers={"stripe-signature": "valid"},
    )
    assert response.status_code == 200
    assert response.json()["status"] == "duplicate"

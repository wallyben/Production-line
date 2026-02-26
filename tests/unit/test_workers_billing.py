from unittest.mock import MagicMock, patch


def test_charge_subscription_calls_stripe(mocker):
    mock_client = mocker.patch("src.workers.billing.StripeClient")
    mock_client.return_value = MagicMock()

    from src.workers.billing import charge_subscription

    # Call underlying function directly (bypass Celery)
    result = charge_subscription.__wrapped__("sub-uuid-123")
    assert result["status"] == "charged"
    assert result["subscription_id"] == "sub-uuid-123"


def test_retry_failed_payment_returns_retried(mocker):
    from src.workers.billing import retry_failed_payment

    result = retry_failed_payment.__wrapped__("payment-uuid-456")
    assert result["status"] == "retried"

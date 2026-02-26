import pytest
import stripe

from src.core.exceptions import PaymentError
from src.services.stripe_client import StripeClient


def test_create_customer_returns_id(mocker):
    mock_customer = mocker.MagicMock()
    mock_customer.id = "cus_test123"
    mocker.patch("stripe.Customer.create", return_value=mock_customer)

    client = StripeClient()
    result = client.create_customer("test@example.com")
    assert result == "cus_test123"


def test_create_customer_raises_payment_error(mocker):
    mocker.patch("stripe.Customer.create", side_effect=stripe.StripeError("API error"))

    client = StripeClient()
    with pytest.raises(PaymentError):
        client.create_customer("test@example.com")


def test_invalid_webhook_raises_payment_error(mocker):
    mocker.patch(
        "stripe.Webhook.construct_event",
        side_effect=stripe.SignatureVerificationError("bad sig", "sig_header"),
    )

    client = StripeClient()
    with pytest.raises(PaymentError, match="Invalid webhook signature"):
        client.construct_webhook_event(b"payload", "bad-sig")

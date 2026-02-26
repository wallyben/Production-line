import stripe

from src.core.config import settings
from src.core.exceptions import PaymentError

stripe.api_key = settings.stripe_secret_key


class StripeClient:
    def create_customer(self, email: str) -> str:
        try:
            customer = stripe.Customer.create(email=email)
            return customer.id
        except stripe.StripeError as exc:
            raise PaymentError(str(exc)) from exc

    def create_subscription(
        self, customer_id: str, price_id: str, idempotency_key: str
    ) -> dict:
        try:
            return stripe.Subscription.create(
                customer=customer_id,
                items=[{"price": price_id}],
                idempotency_key=idempotency_key,
            )  # type: ignore[return-value]
        except stripe.StripeError as exc:
            raise PaymentError(str(exc)) from exc

    def cancel_subscription(self, stripe_subscription_id: str) -> None:
        try:
            stripe.Subscription.cancel(stripe_subscription_id)
        except stripe.StripeError as exc:
            raise PaymentError(str(exc)) from exc

    def construct_webhook_event(self, payload: bytes, sig_header: str) -> stripe.Event:
        try:
            return stripe.Webhook.construct_event(
                payload, sig_header, settings.stripe_webhook_secret
            )
        except (stripe.SignatureVerificationError, ValueError) as exc:
            raise PaymentError("Invalid webhook signature") from exc

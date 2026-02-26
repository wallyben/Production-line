from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail

from src.core.config import settings
from src.core.exceptions import DomainError


class EmailClient:
    def __init__(self) -> None:
        self._client = SendGridAPIClient(settings.sendgrid_api_key)

    def send_transactional(
        self, to_email: str, template_id: str, dynamic_data: dict
    ) -> None:
        message = Mail(
            from_email=settings.sendgrid_from_email,
            to_emails=to_email,
        )
        message.template_id = template_id
        message.dynamic_template_data = dynamic_data
        response = self._client.send(message)
        if response.status_code >= 400:
            raise DomainError(f"Email send failed: {response.status_code}")

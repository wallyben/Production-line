from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    # App
    app_env: str = "development"
    secret_key: str
    access_token_expire_minutes: int = 60

    # Database
    database_url: str

    # Redis / Celery
    redis_url: str = "redis://localhost:6379/0"
    celery_broker_url: str = "redis://localhost:6379/1"
    celery_result_backend: str = "redis://localhost:6379/1"

    # Stripe
    stripe_secret_key: str
    stripe_webhook_secret: str

    # SendGrid
    sendgrid_api_key: str
    sendgrid_from_email: str
    email_template_welcome: str = ""
    email_template_payment_success: str = ""
    email_template_payment_failed: str = ""
    email_template_product_delivery: str = ""

    # Storage
    aws_access_key_id: str = ""
    aws_secret_access_key: str = ""
    aws_s3_bucket: str = "production-line-products"
    aws_region: str = "us-east-1"

    # Sentry
    sentry_dsn: str = ""

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"


settings = Settings()  # type: ignore[call-arg]

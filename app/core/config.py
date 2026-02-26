from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Database
    postgres_host: str = "postgres"
    postgres_port: int = 5432
    postgres_db: str = "revenue"
    postgres_user: str = "app"
    postgres_password: str

    # Redis
    redis_url: str = "redis://redis:6379/0"

    # App
    api_key: str
    secret_key: str
    log_level: str = "INFO"
    environment: str = "development"

    # Sentry
    sentry_dsn: str = ""

    # Ingestion
    poll_interval_seconds: int = 60

    # Output targets
    webhook_url: str = ""
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""

    @property
    def database_url(self) -> str:
        return (
            f"postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )


settings = Settings()  # type: ignore[call-arg]

"""Application settings loaded from environment variables."""

from functools import lru_cache
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_BACKEND_ENV = Path(__file__).resolve().parents[2] / ".env"
_ROOT_ENV = Path(__file__).resolve().parents[3] / ".env"


class Settings(BaseSettings):
    """Configuration values used to initialize the application."""

    model_config = SettingsConfigDict(
        env_file=[str(_ROOT_ENV), str(_BACKEND_ENV)],
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = Field(default="Neighborhood Quality Score API", alias="APP_NAME")
    environment: str = Field(default="development", alias="APP_ENV")
    enable_api_docs: bool = Field(default=True, alias="ENABLE_API_DOCS")
    max_request_body_bytes: int = Field(default=65536, alias="MAX_REQUEST_BODY_BYTES")
    rate_limit_requests_per_minute: int = Field(default=300, alias="RATE_LIMIT_RPM")
    frontend_origin_raw: str = Field(
        default="http://localhost:5173,http://127.0.0.1:5173,http://localhost:4173",
        alias="FRONTEND_ORIGIN",
    )

    postgres_db: str = Field(default="neighbourhood_score", alias="POSTGRES_DB")
    postgres_user: str = Field(default="nqs_local", alias="POSTGRES_USER")
    postgres_password: str = Field(default="", alias="POSTGRES_PASSWORD")
    postgres_host: str = Field(default="localhost", alias="POSTGRES_HOST")
    postgres_port: int = Field(default=5432, alias="POSTGRES_PORT")
    database_url_override: str | None = Field(default=None, alias="DATABASE_URL")
    db_pool_size: int = Field(default=5, alias="DB_POOL_SIZE")
    db_max_overflow: int = Field(default=10, alias="DB_MAX_OVERFLOW")
    db_pool_recycle: int = Field(default=1800, alias="DB_POOL_RECYCLE")
    db_statement_timeout_ms: int = Field(default=15000, alias="DB_STATEMENT_TIMEOUT_MS")

    def validate_runtime_security(self) -> None:
        """Fail fast if production mode is started with insecure defaults."""
        if self.environment.strip().lower() != "production":
            return
        if not self.database_url_override and (
            not self.postgres_password or "replace_with" in self.postgres_password
        ):
            raise ValueError("POSTGRES_PASSWORD must be set to a non-placeholder value in production.")
        if "*" in self.frontend_origin:
            raise ValueError("Wildcard CORS origin '*' is prohibited in production.")

    @field_validator("database_url_override", mode="before")
    @classmethod
    def _empty_str_to_none(cls, value: str | None) -> str | None:
        if isinstance(value, str) and not value.strip():
            return None
        return value

    @property
    def frontend_origin(self) -> list[str]:
        """Return parsed CORS origins."""
        return [o.strip() for o in self.frontend_origin_raw.split(",") if o.strip()]

    @property
    def database_url(self) -> str:
        """Return SQLAlchemy psycopg3 database URL."""
        if self.database_url_override:
            url = self.database_url_override
            if url.startswith("postgresql://"):
                return url.replace("postgresql://", "postgresql+psycopg://", 1)
            return url
        auth = (
            f"{self.postgres_user}:{self.postgres_password}"
            if self.postgres_password
            else self.postgres_user
        )
        return (
            f"postgresql+psycopg://{auth}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings."""
    return Settings()

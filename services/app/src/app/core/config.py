from functools import cache
from typing import Annotated, Literal

from pydantic import BeforeValidator, Field
from pydantic_settings import BaseSettings, SettingsConfigDict

StripStr = Annotated[str, BeforeValidator(str.strip)]

DeployProfile = Literal["local_nir", "prod"]


class AppBaseSettings(BaseSettings):
    model_config = SettingsConfigDict(
        extra="ignore", env_prefix="", env_nested_delimiter="__"
    )


class PostgresSettings(AppBaseSettings):
    user: StripStr = "storazh_user"
    password: StripStr = "storazh_pass"
    db: StripStr = "storazh_db"


class DbSettings(AppBaseSettings):
    host: StripStr = "localhost"
    port: StripStr = "5432"
    echo: bool = False
    driver_schema: str = "postgresql+asyncpg"


class AuthSettings(AppBaseSettings):
    jwt_secret_str: str = "change-me-in-production"
    jwt_algorithm: str = "HS256"
    access_token_expire: int = Field(default=60, ge=1, description="in minutes")
    refresh_token_expire: int = Field(default=1440, ge=1, description="in minutes")


class SuperadminSettings(AppBaseSettings):
    username: StripStr = "admin"
    email: StripStr = "admin@example.com"
    password: StripStr = "admin12345"


class DemoUserSettings(AppBaseSettings):
    username: StripStr = "demo"
    email: StripStr = "demo@example.com"
    password: StripStr = "demo12345"


class AppSettings(AppBaseSettings):
    show_swagger: bool = True
    api_prefix: str = "/api/strazh/v1"
    deploy_profile: DeployProfile = "local_nir"
    frontend_url: StripStr = "http://127.0.0.1:5173"


class RedisSettings(AppBaseSettings):
    url: StripStr = "redis://localhost:6379/0"


class RagSettings(AppBaseSettings):
    model_config = SettingsConfigDict(env_prefix="RAG_")

    base_url: StripStr = "http://127.0.0.1:8001"
    internal_token: StripStr = "strazh-internal-token"
    timeout_seconds: int = 90
    fallback_on_error: bool = True


class SmtpSettings(AppBaseSettings):
    model_config = SettingsConfigDict(env_prefix="SMTP_")

    host: StripStr = ""
    port: int = 587
    user: StripStr = ""
    password: StripStr = ""
    from_email: StripStr = "noreply@strazh.local"
    use_tls: bool = True
    use_ssl: bool = False
    enabled: bool = False


class Settings(AppBaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        env_prefix="",
        env_nested_delimiter="_",
        env_nested_max_split=1,
    )

    postgres: PostgresSettings = Field(default_factory=PostgresSettings)
    db: DbSettings = Field(default_factory=DbSettings)
    auth: AuthSettings = Field(default_factory=AuthSettings)
    app: AppSettings = Field(default_factory=AppSettings)
    superadmin: SuperadminSettings = Field(default_factory=SuperadminSettings)
    demo_user: DemoUserSettings = Field(default_factory=DemoUserSettings)
    redis: RedisSettings = Field(default_factory=RedisSettings)
    rag: RagSettings = Field(default_factory=RagSettings)
    smtp: SmtpSettings = Field(default_factory=SmtpSettings)

    @property
    def db_url(self) -> str:
        return (
            f"{self.db.driver_schema}://"
            f"{self.postgres.user}:{self.postgres.password}@"
            f"{self.db.host}:{self.db.port}"
            f"/{self.postgres.db}"
        )

    @property
    def use_arq_worker(self) -> bool:
        return self.app.deploy_profile == "prod"


@cache
def get_settings() -> Settings:
    return Settings()

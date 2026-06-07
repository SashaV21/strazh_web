from functools import cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class RagSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    host_ip: str = "host.docker.internal"
    llm_model: str = "qwen2.5:3b-instruct-q4_K_M"
    embedding_model: str = "cointegrated/rubert-tiny2"
    chroma_db_path: str = "chroma_db"
    top_k: int = 2
    internal_token: str = "strazh-internal-token"
    redis_url: str = "redis://localhost:6379/1"
    cache_ttl_seconds: int = 86400


@cache
def get_settings() -> RagSettings:
    return RagSettings()

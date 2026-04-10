from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_log_level: str = "info"
    database_url: str
    llama_base_url: str = "http://localhost:8080"
    llama_model_name: str = "local-model"
    llama_http_timeout_s: float = 120.0
    allow_sql_execute: bool = False


@lru_cache
def get_settings() -> Settings:
    return Settings()

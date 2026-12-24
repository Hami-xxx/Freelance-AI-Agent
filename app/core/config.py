from functools import lru_cache

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    APP_NAME: str = "Freelance AI Agent"
    APP_ENV: str = "development"
    DEBUG: bool = False

    BOT_TOKEN: SecretStr
    ADMIN_ID: int

    DATABASE_URL: SecretStr

    KARLANCER_BASE_URL: str = "https://karlancer.com"

    LOG_LEVEL: str = "INFO"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
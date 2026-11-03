"""Runtime configuration.

Values come from environment variables prefixed with ``API_`` (e.g. ``API_ENVIRONMENT``)
or from ``apps/api/.env``. Secrets never go in code; see ``.env.example`` for the keys.
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="API_", extra="ignore")

    environment: str = "development"
    # Origins allowed to call the API from a browser: the Next.js dev server by default.
    cors_origins: list[str] = ["http://localhost:3000"]


@lru_cache
def get_settings() -> Settings:
    return Settings()

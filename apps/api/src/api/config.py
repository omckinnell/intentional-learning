"""Runtime configuration.

Values come from environment variables prefixed with ``API_`` (e.g. ``API_ENVIRONMENT``)
or from ``apps/api/.env``. Secrets never go in code; see ``.env.example`` for the keys.
"""

from functools import lru_cache
from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

# apps/api/src/api/config.py -> repository root
REPO_ROOT = Path(__file__).resolve().parents[4]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="API_", extra="ignore")

    environment: str = "development"
    # Origins allowed to call the API from a browser: the Next.js dev server by default.
    cors_origins: list[str] = ["http://localhost:3000"]
    # Local Homebrew Postgres by default (see the repository README).
    database_url: str = "postgresql+psycopg://localhost/intentional_learning"
    content_dir: Path = REPO_ROOT / "content"
    # Supabase project URL, e.g. https://abcd.supabase.co. Sign-in tokens are checked against
    # its published public keys, so no secret is needed. Unset: signed-in endpoints return 503.
    supabase_url: str | None = None
    # Claude API key, read from ANTHROPIC_API_KEY (the SDK's own name, so no API_ prefix).
    # SecretStr keeps it out of logs and error messages. Unset: the companion returns 503.
    anthropic_api_key: SecretStr | None = Field(default=None, validation_alias="ANTHROPIC_API_KEY")
    # Supabase's service-role key, used only to delete a reader's sign-in when they delete their
    # account (D-058). Secret. Unset: deleting an account removes everything in our database,
    # but the sign-in email stays with Supabase until removed by hand.
    supabase_service_role_key: SecretStr | None = None
    companion_model: str = "claude-haiku-5-5"  # D-035
    companion_effort: str = "medium"
    # The connection judge (D-044); offline, so it's tuned against its eval like the companion.
    judge_model: str = "claude-haiku-5-5"
    judge_effort: str = "medium"
    # Who may use the review tool (D-046): Supabase user id -> the name recorded as reviewed_by
    # (D-022), e.g. API_REVIEWERS='{"6f96...": "founder"}'. Empty: nobody can review.
    reviewers: dict[str, str] = {}
    # Publish or reject candidates on the judge's verdict alone, labelled AI-reviewed (D-048,
    # founder's choice). False sends them to the review queue instead.
    trust_judge: bool = True


@lru_cache
def get_settings() -> Settings:
    return Settings()

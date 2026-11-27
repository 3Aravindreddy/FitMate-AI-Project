"""Application settings loaded from environment variables."""

from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]
ENV_PATH = BASE_DIR / ".env"


class Settings(BaseSettings):
    """Typed configuration for FitMate AI backend."""

    app_name: str = "FitMate AI"
    app_version: str = "1.0.0"
    fitmate_ai_provider: str = "gemini"
    fitmate_ai_api_key: str = ""
    fitmate_ai_model: str = "gemini-3.5-flash-lite"
    fitmate_ai_base_url: str = "https://generativelanguage.googleapis.com/v1beta"
    fitmate_ai_timeout_seconds: float = 12.0
    fitmate_database_url: str = f"sqlite:///{(BASE_DIR / 'backend' / 'fitmate.db').as_posix()}"
    fitmate_cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    model_config = SettingsConfigDict(
        env_file=str(ENV_PATH),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origins_list(self) -> List[str]:
        """Return parsed list of CORS origins."""
        return [o.strip() for o in self.fitmate_cors_origins.split(",") if o.strip()]

    @property
    def database_url(self) -> str:
        """Return a SQLAlchemy URL using psycopg v3 for standard PostgreSQL URLs.

        Local SQLite URLs are intentionally returned unchanged. Supabase commonly
        supplies either ``postgres://`` or ``postgresql://``; SQLAlchemy's
        explicit ``postgresql+psycopg://`` dialect selects the installed psycopg
        v3 driver without changing credentials or logging the URL.
        """
        url = self.fitmate_database_url.strip()
        if url.startswith("postgres://"):
            return f"postgresql+psycopg://{url.removeprefix('postgres://')}"
        if url.startswith("postgresql://"):
            return f"postgresql+psycopg://{url.removeprefix('postgresql://')}"
        return url

    @property
    def is_sqlite(self) -> bool:
        """Whether the active database URL targets SQLite."""
        return self.database_url.startswith("sqlite")

    @property
    def has_external_ai(self) -> bool:
        """Whether external AI inference is enabled and configured with a key."""
        return bool(
            self.fitmate_ai_api_key.strip()
            and self.fitmate_ai_provider.strip().lower() != "rules_only"
        )


@lru_cache
def get_settings() -> Settings:
    """Return cached settings instance."""
    return Settings()

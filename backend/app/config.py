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

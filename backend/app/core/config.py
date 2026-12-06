from pathlib import Path
from functools import lru_cache
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


ROOT_DIR = Path(__file__).resolve().parents[3]
BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    APP_NAME: str = "CareerCompass AI"
    APP_ENV: str = "development"
    SECRET_KEY: str = "dev-secret-change-in-production-careercompass-ai"
    SESSION_EXPIRE_HOURS: int = 168
    SESSION_COOKIE_NAME: str = "careercompass_session"
    FRONTEND_URL: str = "http://localhost:3000"
    CORS_ORIGINS: str = "http://localhost:3000,http://127.0.0.1:3000"

    # Database: PostgreSQL primary, SQLite supported for zero-config local dev
    DATABASE_URL: str = f"sqlite:///{(BACKEND_DIR / 'careercompass_dev.db').as_posix()}"

    # OpenRouter + NVIDIA Nemotron
    OPENROUTER_API_KEY: str = "YOUR_EXISTING_OPENROUTER_API_KEY"
    OPENROUTER_BASE_URL: str = "https://openrouter.ai/api/v1"
    OPENROUTER_MODEL: str = "nvidia/nemotron-3-ultra-550b-a55b:free"
    OPENROUTER_FALLBACK_MODEL: str = "nvidia/nemotron-3-nano-30b-a3b:free"
    OPENROUTER_EMBEDDING_MODEL: str = ""
    OPENROUTER_TIMEOUT_SECONDS: int = 45

    # External integrations
    GITHUB_TOKEN: str = ""
    JOB_FEED_REMOTIVE_ENABLED: bool = True
    JOB_FEED_ARBEITNOW_ENABLED: bool = True
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM_EMAIL: str = ""

    # Private resume storage
    RESUME_STORAGE_DIR: str = str((BACKEND_DIR / "storage" / "resumes").as_posix())
    MAX_RESUME_SIZE_MB: int = 10

    model_config = SettingsConfigDict(
        env_file=[str(ROOT_DIR / ".env"), str(BACKEND_DIR / ".env")],
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origins_list(self) -> List[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    @property
    def is_openrouter_configured(self) -> bool:
        key = (self.OPENROUTER_API_KEY or "").strip()
        return bool(key) and key != "YOUR_EXISTING_OPENROUTER_API_KEY" and not key.startswith("YOUR_")

    @property
    def is_email_configured(self) -> bool:
        return bool(self.SMTP_HOST and self.SMTP_USER and self.SMTP_PASSWORD)


@lru_cache
def get_settings() -> Settings:
    return Settings()

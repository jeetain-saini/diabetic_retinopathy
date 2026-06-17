"""Typed application configuration (12-factor, env-driven).

All settings come from environment variables or a `.env` file. Nothing secret
is ever hard-coded. Import the singleton via `from app.core.config import settings`.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        # Resolve .env whether the app is launched from repo root or backend/.
        env_file=(".env", "../.env", "backend/.env"),
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # --- App ---
    app_name: str = "RetinaIQ"
    environment: Literal["local", "staging", "production"] = "local"
    debug: bool = True
    api_v1_prefix: str = "/api/v1"
    # CORS allowlist (override via CORS_ORIGINS env as JSON array).
    cors_origins: list[str] = Field(
        default_factory=lambda: ["http://localhost:3000", "http://127.0.0.1:3000"]
    )

    # --- AI / classification ---
    classifier_backend: Literal["gemini", "onnx", "torch"] = "gemini"
    google_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"
    explanation_use_llm: bool = True
    # Quality gate thresholds (tuned for fundus photography).
    quality_min_blur_variance: float = 40.0
    quality_min_brightness: float = 0.12
    quality_max_brightness: float = 0.97
    # Pre-Gemini compression.
    image_max_edge: int = 1024
    image_jpeg_quality: int = 85
    max_upload_bytes: int = 15 * 1024 * 1024  # 15 MB

    # --- Infrastructure ---
    # Local default is SQLite so the app runs with zero external infra. Set
    # DATABASE_URL to a postgresql+asyncpg://... URL in .env / compose for prod.
    database_url: str = "sqlite+aiosqlite:///./retinaiq.db"
    redis_url: str = ""  # empty => in-process cache fallback
    db_pool_size: int = 10
    db_max_overflow: int = 20
    db_pool_timeout: int = 30
    db_echo: bool = False

    # --- Storage ---
    upload_dir: str = "uploads"
    thumbnail_size: int = 320

    # --- API behavior ---
    default_page_size: int = 20
    max_page_size: int = 100
    high_risk_min_severity: int = 3   # ICDR Severe+ are "high-risk"
    dashboard_cache_ttl: int = 30     # seconds

    # --- Security (Phase 3) ---
    jwt_secret: str = "change-me-in-production-please-use-a-long-random-secret"
    jwt_algorithm: str = "HS256"
    access_token_ttl_minutes: int = 15
    refresh_token_ttl_days: int = 7
    cookie_secure: bool = False          # True behind HTTPS in production
    cookie_samesite: str = "lax"
    # Rate limits (slowapi syntax)
    rate_limit_default: str = "120/minute"
    rate_limit_auth: str = "5/minute"
    rate_limit_upload: str = "30/hour"

    @property
    def is_production(self) -> bool:
        return self.environment == "production"

    @property
    def is_sqlite(self) -> bool:
        return self.database_url.startswith("sqlite")


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()

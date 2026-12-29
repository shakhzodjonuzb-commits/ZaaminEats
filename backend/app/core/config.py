from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import List


def _normalize_database_url(url: str) -> str:
    """Normalize Render/Heroku postgres:// URLs for SQLAlchemy psycopg3 driver."""
    if url.startswith("postgres://"):
        return url.replace("postgres://", "postgresql+psycopg://", 1)
    if url.startswith("postgresql://") and "+psycopg" not in url and "+psycopg2" not in url:
        return url.replace("postgresql://", "postgresql+psycopg://", 1)
    return url


def _split_csv(value: str) -> List[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


@dataclass(frozen=True)
class Settings:
    env: str = field(default_factory=lambda: os.getenv("ENV", "development"))
    demo_mode: bool = field(default_factory=lambda: os.getenv("DEMO_MODE", "true").lower() == "true")
    auto_demo_enabled: bool = field(default_factory=lambda: os.getenv("AUTO_DEMO_ENABLED", "true").lower() == "true")
    auto_demo_step_seconds: int = field(default_factory=lambda: int(os.getenv("AUTO_DEMO_STEP_SECONDS", "6")))
    log_level: str = field(default_factory=lambda: os.getenv("LOG_LEVEL", "INFO"))

    database_url: str = field(
        default_factory=lambda: _normalize_database_url(
            os.getenv("DATABASE_URL", "postgresql+psycopg://zaamineats:change_me_local_password@localhost:5432/zaamineats")
        )
    )

    jwt_secret: str = field(default_factory=lambda: os.getenv("JWT_SECRET", "dev-only-insecure-secret-change-me-32b"))
    jwt_access_expires_minutes: int = field(default_factory=lambda: int(os.getenv("JWT_ACCESS_EXPIRES_MINUTES", "60")))

    netlify_identity_site_url: str = field(default_factory=lambda: os.getenv("NETLIFY_IDENTITY_SITE_URL", "").rstrip("/"))
    netlify_identity_jwt_secret: str = field(default_factory=lambda: os.getenv("NETLIFY_IDENTITY_JWT_SECRET", ""))
    netlify_identity_jwt_aud: str = field(default_factory=lambda: os.getenv("NETLIFY_IDENTITY_JWT_AUD", ""))

    cors_origins: List[str] = field(
        default_factory=lambda: _split_csv(
            os.getenv("CORS_ORIGINS", "http://localhost:5173,https://zaamineats.netlify.app")
        )
    )

    routing_provider: str = field(default_factory=lambda: os.getenv("ROUTING_PROVIDER", "demo_estimate"))
    routing_api_key: str = field(default_factory=lambda: os.getenv("ROUTING_API_KEY", ""))
    media_local_dir: str = field(default_factory=lambda: os.getenv("MEDIA_LOCAL_DIR", "./uploads"))

    @property
    def is_production(self) -> bool:
        return self.env.lower() == "production"


settings = Settings()

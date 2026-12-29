from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]
ROOT_DIR = BASE_DIR.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "ZaaminEats"
    app_env: Literal["demo", "production"] = "demo"
    debug: bool = False
    secret_key: str = "zaamineats-demo-secret-change-before-production"
    token_ttl_hours: int = 24 * 7
    database_url: str = f"sqlite:///{(BASE_DIR / 'zaamineats.db').as_posix()}"
    media_dir: str = str(BASE_DIR / "media")
    cors_origins: str = (
        "http://localhost:5173,http://localhost:5174,http://localhost:5175,http://localhost:5176,"
        "http://127.0.0.1:5173,http://127.0.0.1:5174,http://127.0.0.1:5175,http://127.0.0.1:5176"
    )
    demo_otp_enabled: bool = True
    demo_otp_code: str = "246810"
    demo_password: str = "Demo1234!"
    upload_max_bytes: int = 4 * 1024 * 1024
    public_base_url: str = "http://localhost:8000"
    request_log_level: str = "INFO"

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def is_demo(self) -> bool:
        return self.app_env == "demo"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()

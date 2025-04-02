"""إعدادات التطبيق المقروءة من متغيرات البيئة أو ملف .env."""

from functools import lru_cache
from pathlib import Path

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "نظام إدارة الطوابير الموحد"
    api_prefix: str = "/api/v1"
    debug: bool = True

    database_url: str = "sqlite+aiosqlite:///./qms.db"

    jwt_secret_key: str = "change-this-secret-in-production"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    refresh_token_expire_days: int = 30

    cors_origins: list[str] = ["*"]

    # حساب خدمة Firebase (واجهة HTTP v1). الملف فيه مفتاح خاص ولا يُرفع إلى Git.
    fcm_service_account_file: str = str(
        BASE_DIR.parent / "firbase" / "qmsq-71d6f-52d0d909270c.json"
    )

    service_time_sample_size: int = 10
    # يُرسل إشعار الاقتراب عندما يصبح هذا العدد من الأشخاص أمام المواطن
    notify_before_positions: int = 5

    default_page_size: int = 20
    max_page_size: int = 100

    @field_validator("cors_origins", mode="before")
    @classmethod
    def split_origins(cls, value: object) -> object:
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()

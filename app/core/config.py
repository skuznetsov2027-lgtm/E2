from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite+aiosqlite:///./task_tracker.db"

    UPLOAD_DIR: Path = Path("uploads")
    MAX_FILE_SIZE: int = 5 * 1024 * 1024  # 5 МБ
    ALLOWED_MIME_TYPES: set[str] = {
        "image/jpeg",
        "image/png",
        "application/pdf",
        "text/plain",
    }

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
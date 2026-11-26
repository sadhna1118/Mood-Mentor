"""Configuration settings for MoodMentor platform."""
import os
import secrets
from typing import List, Union
from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from cryptography.fernet import Fernet


class Settings(BaseSettings):
    APP_NAME: str = "MoodMentor"
    APP_ENV: str = "development"
    DEBUG: bool = False
    API_V1_PREFIX: str = "/api/v1"

    # Database (PostgreSQL URL supplied via .env / environment; SQLite fallback for local dev/tests)
    DATABASE_URL: str = "postgresql+asyncpg://localhost:5432/moodmentor_db"
    FALLBACK_SQLITE_URL: str = "sqlite+aiosqlite:///./moodmentor.db"

    # Security & JWT (Loaded from .env / env; ephemeral random fallback ONLY for non-production dev/tests)
    JWT_SECRET_KEY: str = Field(default_factory=lambda: secrets.token_urlsafe(32))
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    ENCRYPTION_KEY: str = Field(default_factory=lambda: Fernet.generate_key().decode())

    # CORS
    CORS_ORIGINS: Union[List[str], str] = [
        "http://localhost:8501",
        "http://127.0.0.1:8501",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
    ]

    # Rate Limiting
    RATE_LIMIT_LOGIN: str = "5/minute"
    RATE_LIMIT_ANALYZE: str = "30/minute"
    RATE_LIMIT_DEFAULT: str = "60/minute"

    # Constraints
    MAX_JOURNAL_LENGTH: int = 5000
    MAX_UPLOAD_SIZE_BYTES: int = 2 * 1024 * 1024  # 2MB

    # ML Engine
    MODEL_NAME: str = "bhadresh-savani/distilbert-base-uncased-emotion"
    USE_GPU: bool = False

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> List[str]:
        if isinstance(v, str):
            return [i.strip() for i in v.split(",") if i.strip()]
        return v

    @field_validator("ENCRYPTION_KEY")
    @classmethod
    def validate_fernet_key(cls, v: str) -> str:
        try:
            Fernet(v.encode() if isinstance(v, str) else v)
        except Exception as exc:
            raise ValueError(f"Invalid Fernet encryption key: {exc}") from exc
        return v

    @model_validator(mode="after")
    def validate_production_secrets(self) -> "Settings":
        if self.APP_ENV.lower() == "production":
            if not os.environ.get("JWT_SECRET_KEY") and not os.path.exists(".env"):
                raise ValueError("JWT_SECRET_KEY must be explicitly set in production environment.")
            if not os.environ.get("ENCRYPTION_KEY") and not os.path.exists(".env"):
                raise ValueError("ENCRYPTION_KEY must be explicitly set in production environment.")
        return self


settings = Settings()

import os
from typing import List, Optional
from pydantic import AnyHttpUrl
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    PROJECT_NAME: str = "ArenalAI"
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = "supersecretkeychangeinproduction1234567890"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    REFRESH_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 30  # 30 days
    ALGORITHM: str = "HS256"

    # Database
    POSTGRES_SERVER: Optional[str] = None
    POSTGRES_USER: Optional[str] = "postgres"
    POSTGRES_PASSWORD: Optional[str] = "postgres"
    POSTGRES_DB: Optional[str] = "arenalai"
    POSTGRES_PORT: str = "5432"
    DATABASE_URL: Optional[str] = None

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # Sports APIs
    CRICBUZZ_API_KEY: str = "mock_cricbuzz_key"
    ESPN_API_KEY: str = "mock_espn_key"
    API_FOOTBALL_KEY: str = "mock_football_key"
    SPORTMONKS_API_KEY: str = "mock_sportmonks_key"

    # LLM Settings
    OPENAI_API_KEY: str = "mock_openai_key"
    OPENAI_BASE_URL: Optional[str] = None
    MODEL_NAME: str = "gpt-4o-mini"

    # Vector Search
    EMBEDDING_MODEL_NAME: str = "all-MiniLM-L6-v2"
    VECTOR_DB_PATH: str = "./vector_db"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )

    def get_database_url(self) -> str:
        """Returns PostgreSQL URL if configured, otherwise falls back to local SQLite."""
        if self.DATABASE_URL:
            # If postgres:// is used (common in deployment platforms), replace with postgresql://
            url = self.DATABASE_URL
            if url.startswith("postgres://"):
                url = url.replace("postgres://", "postgresql+asyncpg://", 1)
            elif url.startswith("postgresql://") and not url.startswith("postgresql+asyncpg://"):
                url = url.replace("postgresql://", "postgresql+asyncpg://", 1)
            return url

        if self.POSTGRES_SERVER:
            return f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_SERVER}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        
        # SQLite async fallback
        db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "arenalai.db")
        return f"sqlite+aiosqlite:///{db_path}"

    def get_sync_database_url(self) -> str:
        """Returns sync PostgreSQL URL or sync SQLite URL (needed for Celery / Alembic)."""
        async_url = self.get_database_url()
        if "postgresql+asyncpg://" in async_url:
            return async_url.replace("postgresql+asyncpg://", "postgresql://")
        elif "sqlite+aiosqlite://" in async_url:
            return async_url.replace("sqlite+aiosqlite://", "sqlite://")
        return async_url

settings = Settings()

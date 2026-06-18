"""
Configuration settings for ScoutAI backend.
Uses pydantic-settings for environment variable management.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache
from pathlib import Path


class Settings(BaseSettings):
    """Application settings from environment variables."""

    # Database
    database_url: str

    # Redis
    redis_url: str

    # OpenAI
    openai_api_key: str

    # Vector DB
    chroma_persist_dir: str = "./chroma_data"

    # Environment
    env: str = "development"
    log_level: str = "INFO"

    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_title: str = "ScoutAI API"
    api_version: str = "1.0.0"

    # Rate Limiting
    rate_limit_per_hour: int = 100
    rate_limit_per_day: int = 1000

    # Scraping
    fbref_user_agent: str = "ScoutAI-Bot/1.0"
    scrape_delay_seconds: int = 3

    # CORS
    cors_origins: list[str] = ["http://localhost:3000", "http://localhost:8000"]

    model_config = SettingsConfigDict(
        env_file=str(Path(__file__).parent.parent / ".env"),
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


# Convenience exports
settings = get_settings()

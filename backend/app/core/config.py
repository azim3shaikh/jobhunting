"""Application configuration using Pydantic Settings."""

import os
from functools import lru_cache
from typing import List, Optional, Union
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse
from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # Application
    APP_ENV: str = Field(default="development", description="Environment: development, staging, production")
    APP_HOST: str = Field(default="0.0.0.0", description="Host to bind")
    APP_PORT: int = Field(default=8000, description="Port to bind")
    SECRET_KEY: str = Field(..., description="Secret key for JWT signing (min 32 chars)")
    DEBUG: bool = Field(default=False, description="Enable debug mode")

    # Database
    DATABASE_URL: str = Field(..., description="PostgreSQL connection URL")
    DATABASE_POOL_SIZE: int = Field(default=10, description="Connection pool size")
    DATABASE_MAX_OVERFLOW: int = Field(default=20, description="Max overflow connections")

    @model_validator(mode="before")
    @classmethod
    def fill_database_url(cls, data: object) -> object:
        if not isinstance(data, dict):
            data = {}
        if data.get("DATABASE_URL") or os.getenv("DATABASE_URL"):
            return data
        for key in (
            "POSTGRES_URL",
            "POSTGRES_PRISMA_URL",
            "DATABASE_URL_UNPOOLED",
            "POSTGRES_URL_NON_POOLING",
        ):
            value = data.get(key) or os.getenv(key)
            if value:
                data["DATABASE_URL"] = value
                break
        return data

    @field_validator("DATABASE_URL", mode="before")
    @classmethod
    def normalize_database_url(cls, v: str) -> str:
        if isinstance(v, str):
            v = v.strip()
            if v.startswith("postgres://"):
                v = v.replace("postgres://", "postgresql+asyncpg://", 1)
            elif v.startswith("postgresql://"):
                v = v.replace("postgresql://", "postgresql+asyncpg://", 1)
            parsed = urlparse(v)
            # asyncpg does not accept libpq query params such as sslmode/channel_binding
            query = [
                (key, value)
                for key, value in parse_qsl(parsed.query, keep_blank_values=True)
                if key.lower() not in {"sslmode", "channel_binding"}
            ]
            v = urlunparse(parsed._replace(query=urlencode(query)))
        return v

    @property
    def database_requires_ssl(self) -> bool:
        host = (urlparse(self.DATABASE_URL).hostname or "").lower()
        return host not in {"", "localhost", "127.0.0.1", "::1"}

    # Supabase (optional until Supabase Auth is wired up)
    SUPABASE_URL: str = Field(default="", description="Supabase project URL")
    SUPABASE_ANON_KEY: str = Field(default="", description="Supabase anonymous key")
    SUPABASE_SERVICE_KEY: str = Field(default="", description="Supabase service role key")

    # Ollama
    OLLAMA_BASE_URL: str = Field(default="http://localhost:11434", description="Ollama API base URL")
    OLLAMA_MODEL: str = Field(default="llama3.2:3b", description="Ollama model for generation")
    OLLAMA_EMBED_MODEL: str = Field(default="nomic-embed-text", description="Ollama model for embeddings")
    OLLAMA_TIMEOUT: int = Field(default=120, description="Ollama request timeout in seconds")

    # CORS
    FRONTEND_URL: str = Field(default="http://localhost:3000", description="Frontend URL for CORS")
    ALLOWED_ORIGINS: Union[str, List[str]] = Field(default_factory=lambda: ["http://localhost:3000"])

    @field_validator("ALLOWED_ORIGINS", mode="before")
    @classmethod
    def parse_allowed_origins(cls, v: str | List[str]) -> List[str]:
        if isinstance(v, str):
            v = v.strip()
            if not v:
                return ["http://localhost:3000"]
            return [origin.strip() for origin in v.split(",") if origin.strip()]
        return v

    # Job Sources
    LINKEDIN_EMAIL: Optional[str] = Field(default=None, description="LinkedIn email for scraping")
    LINKEDIN_PASSWORD: Optional[str] = Field(default=None, description="LinkedIn password for scraping")
    INDEED_API_KEY: Optional[str] = Field(default=None, description="Indeed API key")
    INDEED_PUBLISHER_ID: Optional[str] = Field(default=None, description="Indeed publisher ID")

    # Rate Limiting
    RATE_LIMIT_REQUESTS: int = Field(default=100, description="Requests per minute")
    RATE_LIMIT_WINDOW: int = Field(default=60, description="Rate limit window in seconds")

    # Scheduler
    JOB_DISCOVERY_INTERVAL_HOURS: int = Field(default=24, description="Job discovery interval in hours")
    JOB_DISCOVERY_MAX_RESULTS: int = Field(default=50, description="Max results per discovery run")

    # Logging
    LOG_LEVEL: str = Field(default="INFO", description="Logging level")
    LOG_FORMAT: str = Field(default="json", description="Log format: json or console")


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


settings = get_settings()
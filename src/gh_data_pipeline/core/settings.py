# src/gh_data_pipeline/core/settings.py

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import (
    Field,
    HttpUrl,
    PostgresDsn,
    SecretStr,
    ValidationError,
)
from pydantic_settings import BaseSettings, SettingsConfigDict

from gh_data_pipeline.core.base_model import BaseConfigModel
from gh_data_pipeline.core.exceptions import ConfigurationError


# =========================================================
# Database settings
# =========================================================

class DatabaseSettings(BaseConfigModel):
    """Configuration for PostgreSQL database operations."""

    url: PostgresDsn = Field(
        ...,
        description="PostgreSQL connection URL",
    )

    pool_size: int = Field(
        default=5,
        ge=1,
        description="Number of connections maintained in the pool",
    )

    max_overflow: int = Field(
        default=10,
        ge=0,
        description="Maximum connections beyond the pool size",
    )

    pool_timeout: int = Field(
        default=30,
        gt=0,
        description="Maximum seconds to wait for a connection",
    )

    pool_recycle: int = Field(
        default=1800,
        gt=0,
        description="Seconds after which a connection is recycled",
    )

    @property
    def dsn(self) -> str:
        """Return the PostgreSQL connection URL as a string."""

        return str(self.url)


# =========================================================
# HTTP client settings
# =========================================================

class HTTPSettings(BaseConfigModel):
    """Configuration for HTTP client operations."""

    timeout: int = Field(
        default=10,
        ge=1,
        le=60,
    )

    retries: int = Field(
        default=3,
        ge=0,
        le=10,
    )

    user_agent: str = Field(
        default="github-data-pipeline",
    )


# =========================================================
# GitHub settings
# =========================================================

class GitHubSettings(BaseConfigModel):
    """Configuration for GitHub API access."""

    token: SecretStr | None = None

    base_url: HttpUrl = Field(
        default="https://api.github.com",
    )

    api_version: str = Field(
        default="2022-11-28",
    )

    @property
    def token_value(self) -> str | None:
        """Return the GitHub token as a plain string."""

        return (
            self.token.get_secret_value()
            if self.token is not None
            else None
        )


# =========================================================
# Main application settings
# =========================================================

class Settings(BaseSettings):
    """Main application settings."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_nested_delimiter="__",
        env_file_encoding="utf-8",
        extra="ignore",
        frozen=True,
        validate_default=True,
    )

    # -----------------------------------------------------
    # Application
    # -----------------------------------------------------
     
    app_name: str = "gh-recommender-data-pipeline"

    app_env: Literal[
        "development", 
        "testing", 
        "production"
    ] = "development"

    debug: bool = False

    log_level: Literal[
        "DEBUG",
        "INFO", 
        "WARNING", 
        "ERROR", 
        "CRITICAL"
    ] = "INFO"

    # -----------------------------------------------------
    # Database
    # -----------------------------------------------------

    postgres: DatabaseSettings = Field(...)

    # -----------------------------------------------------
    # HTTP client
    # -----------------------------------------------------

    http: HTTPSettings = Field(
        default_factory=HTTPSettings,
    )

    # -----------------------------------------------------
    # GitHub
    # -----------------------------------------------------

    github: GitHubSettings = Field(
        default_factory=GitHubSettings,
    )


# =========================================================
# Settings factory / singleton
# =========================================================

@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Load and cache application settings."""

    try:
        return Settings()

    except ValidationError as exc:
        raise ConfigurationError(
            message="Application configuration validation failed",
            details={
                "errors": [
                    {
                        "location": list(error["loc"]),
                        "type": error["type"],
                        "message": error["msg"],
                    }
                    for error in exc.errors()
                ],
            },
        ) from exc

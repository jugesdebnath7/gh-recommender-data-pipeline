# src/gh_data_pipeline/core/exceptions.py

from __future__ import annotations

from copy import deepcopy
from datetime import datetime
from typing import Any


# =========================================================
# Base application exception
# =========================================================

class BaseExceptionError(Exception):
    """Base exception for the GitHub data pipeline."""

    DEFAULT_CODE = "APPLICATION_ERROR"

    def __init__(
        self,
        message: str,
        *,
        code: str | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message)

        self._message = message
        self._code = code or self.DEFAULT_CODE
        self._details = (
            deepcopy(details) if details is not None else {}
        )

    @property
    def message(self) -> str:
        return self._message

    @property
    def code(self) -> str:
        return self._code

    @property
    def details(self) -> dict[str, Any]:
        return deepcopy(self._details)

    def to_dict(self) -> dict[str, Any]:
        """Return a defensive structured representation."""

        return {
            "type": type(self).__name__,
            "message": self.message,
            "code": self.code,
            "details": self.details,
        }

    def __str__(self) -> str:
        return (
            f"{self.message} "
            f"(code={self.code}, details={self.details})"
        )


# =========================================================
# Pipeline exceptions
# =========================================================

class PipelineError(BaseExceptionError):
    """Base exception for pipeline-related failures."""

    DEFAULT_CODE = "PIPELINE_ERROR"


class ConfigurationError(PipelineError):
    """Raised when application or pipeline configuration is invalid."""

    DEFAULT_CODE = "CONFIGURATION_ERROR"


class CollectionError(PipelineError):
    """Raised when a data collection operation fails."""

    DEFAULT_CODE = "COLLECTION_ERROR"


class DatabaseError(PipelineError):
    """Raised when a database operation fails."""

    DEFAULT_CODE = "DATABASE_ERROR"


class DataValidationError(PipelineError):
    """Raised when collected data fails validation."""

    DEFAULT_CODE = "DATA_VALIDATION_ERROR"


# =========================================================
# External API exceptions
# =========================================================

class ExternalAPIError(BaseExceptionError):
    """Base class for external API-related errors."""

    DEFAULT_CODE = "EXTERNAL_API_ERROR"


# =========================================================
# GitHub API exceptions
# =========================================================

class GitHubAPIError(ExternalAPIError):
    """Raised when a GitHub API request fails."""

    DEFAULT_CODE = "GITHUB_API_ERROR"

    def __init__(
        self,
        status_code: int,
        message: str = "GitHub API request failed",
        *,
        code: str | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:

        self.status_code = status_code

        error_details = deepcopy(details) if details is not None else {}
        error_details["status_code"] = status_code

        super().__init__(
            message=message,
            code=code or self.DEFAULT_CODE,
            details=error_details,
        )


# =========================================================
# GitHub rate-limit exception
# =========================================================

class RateLimitError(GitHubAPIError):
    """Raised when GitHub API rate limits are exceeded."""

    DEFAULT_CODE = "GITHUB_RATE_LIMIT_EXCEEDED"

    def __init__(
        self,
        status_code: int = 403,
        retry_after: int | None = None,
        reset_at: datetime | None = None,
        *,
        is_primary: bool = False,
        is_secondary: bool = False,
    ) -> None:

        self.retry_after = retry_after
        self.reset_at = reset_at
        self.is_primary = is_primary
        self.is_secondary = is_secondary

        super().__init__(
            status_code=status_code,
            message="GitHub API rate limit exceeded",
            code=self.DEFAULT_CODE,
            details={
                "retry_after": retry_after,
                "reset_at": (
                    reset_at.isoformat()
                    if reset_at is not None
                    else None
                ),
                "is_primary": is_primary,
                "is_secondary": is_secondary,
            },
        )


# =========================================================
# GitHub resource exceptions
# =========================================================

class NotFoundError(GitHubAPIError):
    """Raised when a requested GitHub resource is not found."""

    DEFAULT_CODE = "GITHUB_RESOURCE_NOT_FOUND"

    def __init__(
        self,
        resource: str | None = None,
        *,
        status_code: int = 404,
        message: str | None = None,
        code: str | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:

        self.resource = resource

        error_details = deepcopy(details) if details is not None else {}

        if resource is not None:
            error_details["resource"] = resource

        super().__init__(
            status_code=status_code,
            message=message or f"{resource or 'Resource'} not found",
            code=code or self.DEFAULT_CODE,
            details=error_details,
        )


# =========================================================
# API timeout exception
# =========================================================

class APITimeoutError(ExternalAPIError):
    """Raised when an external API request times out."""

    DEFAULT_CODE = "API_TIMEOUT"

    def __init__(
        self,
        message: str = "GitHub API request timed out",
        *,
        timeout: float | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:

        error_details = deepcopy(details) if details is not None else {}

        if timeout is not None:
            error_details["timeout"] = timeout

        super().__init__(
            message=message,
            code=self.DEFAULT_CODE,
            details=error_details,
        )


# =========================================================
# Network exception
# =========================================================

class NetworkError(ExternalAPIError):
    """Raised when a network operation fails."""

    DEFAULT_CODE = "NETWORK_ERROR"

    def __init__(
        self,
        message: str = "Network error while calling GitHub API",
        *,
        details: dict[str, Any] | None = None,
    ) -> None:

        super().__init__(
            message=message,
            code=self.DEFAULT_CODE,
            details=details,
        )

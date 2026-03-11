"""Custom exceptions for the Meridian SDK."""

from __future__ import annotations


class MeridianError(Exception):
    """Base exception for all Meridian SDK errors."""

    def __init__(self, message: str, status_code: int | None = None) -> None:
        self.status_code = status_code
        super().__init__(message)


class AuthenticationError(MeridianError):
    """Raised when the API key is invalid or missing."""


class RateLimitError(MeridianError):
    """Raised when the API rate limit is exceeded."""

    def __init__(self, message: str = "Rate limit exceeded", retry_after: float | None = None) -> None:
        self.retry_after = retry_after
        super().__init__(message, status_code=429)


class NotFoundError(MeridianError):
    """Raised when a requested resource is not found."""

    def __init__(self, message: str = "Resource not found") -> None:
        super().__init__(message, status_code=404)


class ServerError(MeridianError):
    """Raised when the API returns a 5xx error."""

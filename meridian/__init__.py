"""Meridian – Python SDK for macroeconomic data."""

from .client import MeridianClient
from .exceptions import (
    AuthenticationError,
    MeridianError,
    NotFoundError,
    RateLimitError,
    ServerError,
)

__all__ = [
    "MeridianClient",
    "MeridianError",
    "AuthenticationError",
    "RateLimitError",
    "NotFoundError",
    "ServerError",
]

__version__ = "0.1.0"

"""HTTP errors reported by the Gravatar profile API."""

from __future__ import annotations

import httpx


class ProfileNotFoundError(httpx.HTTPStatusError):
    """The requested profile was not found (404)."""


class ProfileServerError(httpx.HTTPStatusError):
    """The profile service encountered an internal error (500)."""


class RateLimitError(httpx.HTTPStatusError):
    """Too many requests (429).

    Attributes:
        limit: Request allowance for the current period.
        remaining: Requests remaining in the current period.
        reset: Unix timestamp when the current period resets.

    Missing or malformed headers give None for the corresponding attribute.
    """

    def __init__(
        self, message: str, *, request: httpx.Request, response: httpx.Response
    ) -> None:
        """Read the optional rate limit headers."""
        super().__init__(message, request=request, response=response)
        self.limit = _header(response, 'X-RateLimit-Limit')
        self.remaining = _header(response, 'X-RateLimit-Remaining')
        self.reset = _header(response, 'X-RateLimit-Reset')


def _header(response: httpx.Response, name: str) -> int | None:
    try:
        return int(response.headers[name])
    except (KeyError, ValueError):
        return None

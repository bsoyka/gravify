"""Gravatar API client for fetching user profiles."""

from __future__ import annotations

import httpx

from gravify.profiles.errors import (
    ProfileNotFoundError,
    ProfileServerError,
    RateLimitError,
)
from gravify.profiles.models import Profile
from gravify.rest_adapter import RestAdapter
from gravify.utils import hash_email


class ProfileAPI:
    """Client for interacting with the Gravatar API."""

    def __init__(
        self,
        *,
        api_key: str | None = None,
        api_base_url: str = 'https://api.gravatar.com/v3',
    ) -> None:
        """Initialize the Gravatar API client.

        Args:
            api_key: The API key to use for authentication.
            api_base_url: The base URL for the Gravatar API.
        """
        self._rest_adapter = RestAdapter(
            api_key=api_key,
            api_base_url=api_base_url,
        )

    def get_profile(self, email: str) -> Profile:
        """Fetch the Gravatar profile for a given email address.

        Args:
            email: The email address to fetch the profile for.

        Raises:
            httpx.HTTPStatusError: For a failed request, including the profile
                errors for missing profiles, rate limits and server failures.

        Returns:
            A Profile object containing the Gravatar profile data.
        """
        hashed_email = hash_email(email)
        response = self._rest_adapter.get(f'/profiles/{hashed_email}')
        try:
            response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            error_type = {
                404: ProfileNotFoundError,
                429: RateLimitError,
                500: ProfileServerError,
            }.get(response.status_code)
            if error_type is None:
                raise
            raise error_type(str(exc), request=exc.request, response=response) from exc
        data = response.json()
        return Profile(**data)

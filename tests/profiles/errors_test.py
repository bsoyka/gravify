"""Exercise profile errors without contacting Gravatar."""

from unittest.mock import patch

import httpx
import pytest

from gravify import ProfileAPI
from gravify.profiles.errors import (
    ProfileNotFoundError,
    ProfileServerError,
    RateLimitError,
)


@pytest.mark.parametrize(
    ('status', 'expected'),
    [
        (404, ProfileNotFoundError),
        (500, ProfileServerError),
        (403, httpx.HTTPStatusError),
    ],
)
def test_profile_error(status: int, expected: type[httpx.HTTPStatusError]) -> None:
    """Preserve HTTP context and unrecognized errors."""
    request = httpx.Request('GET', 'https://example.org')
    response = httpx.Response(status, request=request)
    with (
        patch('httpx.Client.get', return_value=response),
        pytest.raises(expected) as caught,
    ):
        ProfileAPI().get_profile('user@example.org')
    assert type(caught.value) is expected
    assert caught.value.request is request
    assert caught.value.response is response


@pytest.mark.parametrize('limit', ['100', 'invalid'])
def test_rate_limit(limit: str) -> None:
    """Read available headers independently of invalid or missing values."""
    headers = {'X-RateLimit-Limit': limit, 'X-RateLimit-Remaining': '0'}
    if limit == '100':
        headers['X-RateLimit-Reset'] = '1800000000'
    response = httpx.Response(
        429, headers=headers, request=httpx.Request('GET', 'https://example.org')
    )
    with (
        patch('httpx.Client.get', return_value=response),
        pytest.raises(RateLimitError) as caught,
    ):
        ProfileAPI().get_profile('user@example.org')
    assert caught.value.limit == (100 if limit == '100' else None)
    assert caught.value.remaining == 0
    assert caught.value.reset == (1800000000 if limit == '100' else None)

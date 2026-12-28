"""Test image downloads without contacting Gravatar."""

from unittest.mock import patch

import httpx
import pytest

from gravify import AvatarGenerator


def test_download_image() -> None:
    """Use the configured URL and return binary content unchanged."""
    generator = AvatarGenerator(size=128, force_default=True)
    email = 'person@example.com'
    url = generator.generate_url(email)
    image = b'\x89PNG\r\n\x1a\n\x00\xff'
    response = httpx.Response(200, content=image, request=httpx.Request('GET', url))

    with patch('gravify.avatars.generator.httpx.get', return_value=response) as get:
        assert generator.download_image(email) == image
        get.assert_called_once_with(url, follow_redirects=True)


def test_download_image_error() -> None:
    """Raise an HTTP status error instead of returning an error page."""
    generator = AvatarGenerator()
    email = 'person@example.com'
    request = httpx.Request('GET', generator.generate_url(email))
    response = httpx.Response(404, request=request, content=b'Not Found')

    with (
        patch('gravify.avatars.generator.httpx.get', return_value=response),
        pytest.raises(httpx.HTTPStatusError) as exc,
    ):
        generator.download_image(email)

    assert exc.value.response is response

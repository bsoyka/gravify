"""Tests for Gravatar avatar URL generation."""

import pytest

from gravify.avatars.exceptions import (
    InitialsAndNameError,
    InitialsDefaultImageNotSetError,
)
from gravify.avatars.generator import AvatarGenerator
from gravify.avatars.options import DefaultImage, Rating
from gravify.utils import hash_email


@pytest.mark.parametrize(
    ('generator', 'expected'),
    [
        (AvatarGenerator(), {}),
        (AvatarGenerator(size=80, rating=Rating.G, force_default=False), {}),
        (
            AvatarGenerator(
                size=128,
                default_image=DefaultImage.MYSTERY_PERSON,
                force_default=True,
                rating=Rating.PG,
            ),
            {'s': 128, 'd': 'mp', 'f': 'y', 'r': 'pg'},
        ),
        (
            AvatarGenerator(default_image='https://example.org/avatar.png'),
            {'d': 'https://example.org/avatar.png'},
        ),
        (
            AvatarGenerator(default_image=DefaultImage.INITIALS, initials='AL'),
            {'d': 'initials', 'initials': 'AL'},
        ),
        (
            AvatarGenerator(default_image=DefaultImage.INITIALS, name='Ada Lovelace'),
            {'d': 'initials', 'name': 'Ada Lovelace'},
        ),
    ],
)
def test_generate_parameters(
    generator: AvatarGenerator, expected: dict[str, str | int]
) -> None:
    """Include custom options and omit Gravatar defaults."""
    assert generator._generate_parameters() == expected  # noqa: SLF001


def test_switch_initials_and_name() -> None:
    """Setting either option clears the previous one."""
    generator = AvatarGenerator(default_image=DefaultImage.INITIALS, name='Ada')
    generator.initials = 'AL'
    assert generator.name is None
    generator.name = 'Ada Lovelace'
    assert generator.initials is None


def test_conflicting_options() -> None:
    """Reject simultaneous initials and name."""
    with pytest.raises(InitialsAndNameError):
        AvatarGenerator(default_image=DefaultImage.INITIALS, initials='AL', name='Ada')


def test_missing_initials_image() -> None:
    """Require the initials image for both options."""
    with pytest.raises(InitialsDefaultImageNotSetError):
        AvatarGenerator(initials='AL')
    with pytest.raises(InitialsDefaultImageNotSetError):
        AvatarGenerator(default_image=DefaultImage.RETRO, name='Ada')


@pytest.mark.parametrize(
    ('generator', 'suffix'),
    [
        (AvatarGenerator(), ''),
        (AvatarGenerator(size=128), '?s=128'),
        (
            AvatarGenerator(default_image=DefaultImage.INITIALS, name='Ada Lovelace'),
            '?d=initials&name=Ada+Lovelace',
        ),
    ],
)
def test_generate_url(generator: AvatarGenerator, suffix: str) -> None:
    """Append a query string only when options are present."""
    email = 'ada@example.org'
    assert (
        generator.generate_url(email)
        == f'https://gravatar.com/avatar/{hash_email(email)}{suffix}'
    )

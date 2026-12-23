import pytest

from pydantic import ValidationError

from twiggy.auth import (
    hash_password,
    verify_password,
    hash_token
)

from twiggy.models import Signup


def test_correct_password():

    password = "TestPassword123"

    encoded = hash_password(password)

    assert encoded != password

    assert verify_password(password, encoded)


def test_wrong_password():

    encoded = hash_password("TestPassword123")

    assert not verify_password("wrong", encoded)


def test_password_salts():

    first = hash_password("TestPassword123")

    second = hash_password("TestPassword123")

    assert first != second


def test_invalid_password_hash():

    assert not verify_password(
        "TestPassword123",
        "invalid_hash"
    )


def test_token_hash():

    token = "sample-test-token"

    digest = hash_token(token)

    assert digest != token

    assert len(digest) == 64

    assert hash_token(token) == digest


def test_short_signup_password():

    with pytest.raises(ValidationError):

        Signup(
            email="test@example.com",
            password="123"
        )
"""Test data encryption and blind indexing."""

import pytest
from cryptography.fernet import InvalidToken

from epic_events.security.encryption import (
    compute_email_index,
    decrypt_text,
    encrypt_text,
)


def test_encryption_round_trip():
    value = "Jean Dupont à Paris"
    encrypted = encrypt_text(value)

    assert encrypted != value.encode("utf-8")
    assert decrypt_text(encrypted) == value


def test_encryption_is_randomized():
    assert encrypt_text("Jean Dupont") != encrypt_text("Jean Dupont")


def test_decryption_rejects_invalid_token():
    with pytest.raises(InvalidToken):
        decrypt_text(b"invalid-token")


def test_email_index_is_deterministic():
    assert (
        compute_email_index("jean@example.com")
        == compute_email_index("jean@example.com")
    )


def test_email_index_is_case_insensitive():
    assert (
        compute_email_index("Jean@example.com")
        == compute_email_index("jean@example.com")
    )


def test_different_emails_have_different_indexes():
    assert (
        compute_email_index("jean@example.com")
        != compute_email_index("marie@example.com")
    )
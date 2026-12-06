"""Provide data encryption and blind indexing utilities."""

import hmac
import os

from cryptography.fernet import Fernet
from dotenv import load_dotenv

load_dotenv()

ENCRYPTION_KEY = os.environ["EPIC_EVENTS_ENCRYPTION_KEY"]

EMAIL_INDEX_KEY = bytes.fromhex(
    os.environ["EPIC_EVENTS_EMAIL_INDEX_KEY"]
)

if len(EMAIL_INDEX_KEY) != 32:
    raise ValueError("The email index key must contain 32 bytes.")

cipher = Fernet(ENCRYPTION_KEY)


def encrypt_text(value: str) -> bytes:
    """Encrypt a UTF-8 string using Fernet."""
    return cipher.encrypt(value.encode("utf-8"))


def decrypt_text(value: bytes) -> str:
    """Decrypt a Fernet-encrypted UTF-8 string."""
    return cipher.decrypt(value).decode("utf-8")


def compute_email_index(email: str) -> bytes:
    """Compute a deterministic blind index for an email address."""
    normalized_email = email.strip().casefold()

    return hmac.digest(
        EMAIL_INDEX_KEY,
        normalized_email.encode("utf-8"),
        "sha256",
    )

"""Define custom SQLAlchemy types for encrypted text."""

from sqlalchemy import LargeBinary
from sqlalchemy.dialects.mysql import MEDIUMBLOB
from sqlalchemy.types import TypeDecorator

from epic_events.security.encryption import (
    decrypt_text,
    encrypt_text,
)


class EncryptedString(TypeDecorator):
    """Encrypt and decrypt strings transparently."""

    impl = LargeBinary
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if value is None:
            return None

        return encrypt_text(value)

    def process_result_value(self, value, dialect):
        if value is None:
            return None

        return decrypt_text(value)


class EncryptedText(EncryptedString):
    """Support longer encrypted text values."""

    impl = MEDIUMBLOB
    cache_ok = True

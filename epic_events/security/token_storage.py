"""Manage persistent local storage of authentication tokens."""

import os

from platformdirs import user_data_path

DATA_DIR = user_data_path("epic_events")
TOKEN_FILE = DATA_DIR / "token"


def save_token(token: str) -> None:
    """Save an authentication token to a local file."""
    try:
        # 0o700: read, write and traverse permissions for the owner only.
        TOKEN_FILE.parent.mkdir(mode=0o700, parents=True, exist_ok=True)

        # Enforce permissions on existing paths (POSIX only;
        # chmod is limited on Windows).
        if os.name == "posix":
            TOKEN_FILE.parent.chmod(0o700)

        # 0o600: read and write permissions for the owner only.
        TOKEN_FILE.touch(mode=0o600, exist_ok=True)

        # Enforce permissions on existing paths (POSIX only;
        # chmod is limited on Windows).
        if os.name == "posix":
            TOKEN_FILE.chmod(0o600)

        TOKEN_FILE.write_text(token, encoding="utf-8")

    except OSError as error:
        raise TokenStorageError(
            "Unable to save authentication token."
        ) from error


def load_token() -> str | None:
    """Load the locally stored authentication token, if available."""
    try:
        return TOKEN_FILE.read_text(encoding="utf-8")
    except FileNotFoundError:
        return None
    except OSError as error:
        raise TokenStorageError(
            "Unable to load authentication token."
        ) from error


def delete_token() -> None:
    """Delete the locally stored authentication token, if it exists."""
    try:
        TOKEN_FILE.unlink(missing_ok=True)
    except OSError as error:
        raise TokenStorageError(
            "Unable to delete authentication token."
        ) from error


class TokenStorageError(Exception):
    """Raised when an authentication token cannot be stored or retrieved."""

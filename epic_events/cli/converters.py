"""Define custom parameter converters for the CLI."""

from decimal import Decimal, InvalidOperation


def parse_decimal(value: str | Decimal) -> Decimal:
    """Convert a value to Decimal or raise a conversion error."""
    if isinstance(value, Decimal):
        return value

    try:
        return Decimal(value)
    except InvalidOperation as exception:
        raise ValueError(
            f"{value!r} is not a valid decimal number."
        ) from exception

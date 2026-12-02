"""Unit tests for CLI parameter converters."""

from decimal import Decimal

import pytest

from epic_events.cli.converters import parse_decimal


@pytest.mark.parametrize(
    "value, expected",
    [
        ("100.50", Decimal("100.50")),
        ("100", Decimal("100")),
        ("0", Decimal("0")),
        ("-100.50", Decimal("-100.50")),
        ("100.123", Decimal("100.123")),
    ],
)
def test_parse_decimal_accepts_valid_string(value, expected):
    """Verify that a valid string is converted to Decimal."""
    result = parse_decimal(value)

    assert isinstance(result, Decimal)
    assert result == expected


def test_parse_decimal_accepts_decimal():
    """Verify that an existing Decimal value is returned unchanged."""
    value = Decimal("100.50")

    result = parse_decimal(value)

    assert result is value


@pytest.mark.parametrize(
    "invalid_value",
    [
        "abc",
        "100,50",
        "",
        " ",
    ],
)
def test_parse_decimal_rejects_invalid_string(invalid_value):
    """Verify that an invalid string raises a ValueError."""
    with pytest.raises(
        ValueError,
        match="is not a valid decimal number",
    ):
        parse_decimal(invalid_value)

"""
Currency Conversion Assistant - Group 25
Module 4: Input Validation

Responsible for validating and normalizing numerical
amounts and currency codes.
"""

import math
import re


# Temporary supported currencies for standalone testing.
# Replace with Module 2's supported currencies during integration.
SUPPORTED_CURRENCIES = {
    "USD", "INR", "EUR", "GBP", "JPY",
    "AUD", "CAD", "CHF", "CNY", "SGD"
}


def normalize_amount(amount):
    """
    Convert a valid numerical input into a positive float.

    Raises:
        ValueError: If the amount is invalid.
    """

    # Reject missing values and Boolean inputs.
    if amount is None or isinstance(amount, bool):
        raise ValueError("INVALID_AMOUNT")

    # Process string-based numerical inputs.
    if isinstance(amount, str):
        amount = amount.strip()

        # Validate comma-separated numerical formats.
        pattern = r"[+-]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?"

        if not re.fullmatch(pattern, amount):
            raise ValueError("INVALID_AMOUNT")

        amount = amount.replace(",", "")

    elif not isinstance(amount, (int, float)):
        raise ValueError("INVALID_AMOUNT")

    # Convert input into a numerical value.
    try:
        numeric_amount = float(amount)

    except (ValueError, TypeError, OverflowError):
        raise ValueError("INVALID_AMOUNT")

    # Reject NaN and Infinity.
    if not math.isfinite(numeric_amount):
        raise ValueError("INVALID_AMOUNT")

    # Only positive amounts are accepted.
    if numeric_amount <= 0:
        raise ValueError("INVALID_AMOUNT")

    return numeric_amount


def validate_amount(amount):
    """
    Check whether an amount is valid.

    Returns:
        bool: True if valid, otherwise False.
    """

    try:
        normalize_amount(amount)
        return True

    except ValueError:
        return False


def normalize_currency_code(currency_code):
    """
    Remove whitespace and convert a currency code
    to uppercase.
    """

    if not isinstance(currency_code, str):
        return None

    return currency_code.strip().upper()


def get_supported_currencies():
    """
    Retrieve supported currency codes dynamically
    from the team's exchange-rate dataset.
    """
    import csv
    from pathlib import Path

    dataset = (
        Path(__file__).resolve().parent.parent
        / "data"
        / "exchange_rates.csv"
    )

    with dataset.open(
        mode="r",
        encoding="utf-8",
        newline=""
    ) as file:
        reader = csv.DictReader(file)

        return {
            row["currency"].strip().upper()
            for row in reader
        }


def validate_currency_code(currency_code):
    """
    Validate a currency code against the supported
    currencies.

    Returns:
        bool: True if supported, otherwise False.
    """

    normalized_code = normalize_currency_code(
        currency_code
    )

    if normalized_code is None:
        return False

    return normalized_code in get_supported_currencies()

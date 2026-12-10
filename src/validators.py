
"""
Input Validation and Normalization
==================================

Provides centralized input validation and normalization
for currency conversion requests.

Responsibilities:
    - Validate numerical conversion amounts.
    - Normalize supported numerical input formats.
    - Reject invalid, non-positive, and non-finite amounts.
    - Normalize currency codes into uppercase representations.
    - Retrieve supported currencies from the exchange rate dataset.
    - Validate currency availability before conversion.

Design principles:
    - Centralized and reusable validation functions.
    - Consistent validation error identifiers.
    - Dataset-driven currency availability.
    - Separation of validation and conversion calculations.
    - Deterministic input processing.

This module does not perform currency conversion calculations
or maintain conversation state. Validated values are passed
to downstream application components for further processing.
"""

import csv
import math
import re
from pathlib import Path


# ---------------------------------------------------------
# Dataset configuration
# ---------------------------------------------------------

# Resolve the dataset path relative to the project directory
# so validation does not depend on the current working directory.

DATASET_PATH = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "exchange_rates.csv"
)


# ---------------------------------------------------------
# Numerical amount normalization
# ---------------------------------------------------------

def normalize_amount(amount):
    """
    Normalize a valid conversion amount into a positive float.

    Supported input formats include integers, floating-point
    numbers, numerical strings, and correctly formatted
    comma-separated numerical strings.

    Args:
        amount (int, float, or str):
            Conversion amount supplied by the user.

    Returns:
        float:
            Normalized, finite, strictly positive amount.

    Raises:
        ValueError:
            With the INVALID_AMOUNT identifier when the input
            is missing, malformed, unsupported, non-finite,
            zero, or negative.

    Examples:
        normalize_amount(100)
            Returns 100.0

        normalize_amount("100.50")
            Returns 100.5

        normalize_amount("1,000.50")
            Returns 1000.5

        normalize_amount("-100")
            Raises ValueError("INVALID_AMOUNT")

    Note:
        This function normalizes user input for conversational
        processing. The currency conversion engine performs
        monetary calculations using Decimal arithmetic.
    """

    # Reject missing values and Boolean inputs.
    # Boolean values must be checked explicitly because bool
    # is a subclass of int in Python.
    if amount is None or isinstance(amount, bool):
        raise ValueError("INVALID_AMOUNT")

    # Process string-based numerical inputs.
    if isinstance(amount, str):
        amount = amount.strip()

        # Accept ordinary numerical strings and correctly
        # grouped thousands separators, with optional decimal
        # places and a leading positive or negative sign.
        pattern = r"[+-]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?"

        if not re.fullmatch(pattern, amount):
            raise ValueError("INVALID_AMOUNT")

        # Remove thousands separators before numerical conversion.
        amount = amount.replace(",", "")

    # Reject unsupported input types.
    elif not isinstance(amount, (int, float)):
        raise ValueError("INVALID_AMOUNT")

    # Convert the validated input into a consistent numerical type.
    try:
        numeric_amount = float(amount)

    except (ValueError, TypeError, OverflowError):
        raise ValueError("INVALID_AMOUNT")

    # Reject non-finite numerical values, including NaN
    # and positive or negative infinity.
    if not math.isfinite(numeric_amount):
        raise ValueError("INVALID_AMOUNT")

    # Currency conversion requires a strictly positive amount.
    if numeric_amount <= 0:
        raise ValueError("INVALID_AMOUNT")

    return numeric_amount


def validate_amount(amount):
    """
    Determine whether a conversion amount is valid.

    Delegates validation to normalize_amount to ensure that
    normalization and validation follow identical rules.

    Args:
        amount:
            Conversion amount supplied by the user.

    Returns:
        bool:
            True when the amount can be normalized into a
            finite, strictly positive float; otherwise, False.

    Examples:
        validate_amount(100)
            Returns True

        validate_amount("1,000.50")
            Returns True

        validate_amount(0)
            Returns False

        validate_amount("abc")
            Returns False

    Note:
        This function provides a Boolean validation interface
        without exposing expected amount validation exceptions
        to the calling component.
    """

    try:
        normalize_amount(amount)
        return True

    except ValueError:
        return False


# ---------------------------------------------------------
# Currency code normalization
# ---------------------------------------------------------

def normalize_currency_code(currency_code):
    """
    Normalize a textual currency code.

    Removes surrounding whitespace and converts the supplied
    value to uppercase for consistent currency matching.

    Args:
        currency_code (str):
            Currency code supplied by the user.

    Returns:
        str or None:
            Normalized uppercase currency code when the input
            is a string; otherwise, None.

    Examples:
        normalize_currency_code("usd")
            Returns "USD"

        normalize_currency_code(" eur ")
            Returns "EUR"

        normalize_currency_code(None)
            Returns None

    Note:
        Normalization does not establish whether a currency
        is supported. Currency availability is checked
        separately against the exchange rate dataset.
    """

    # Currency codes must be supplied as textual values.
    if not isinstance(currency_code, str):
        return None

    return currency_code.strip().upper()


# ---------------------------------------------------------
# Dataset-driven currency availability
# ---------------------------------------------------------

def get_supported_currencies():
    """
    Retrieve supported currency codes from the exchange rate
    dataset.

    The local CSV dataset is the authoritative source of
    supported currency availability. Reading the dataset
    dynamically prevents inconsistencies between validation
    rules and available exchange rate records.

    Returns:
        set[str]:
            Unique normalized currency codes present in
            the exchange rate dataset across all stored dates.

    Raises:
        FileNotFoundError:
            If the exchange rate dataset does not exist.

        OSError:
            If the dataset cannot be opened or read.

        KeyError:
            If the required currency column is missing
            from a data record.

    Note:
        Currency availability for a particular exchange rate
        date is validated separately by the rate repository.
    """

    # Read currency codes using the named CSV column.
    with DATASET_PATH.open(
        mode="r",
        encoding="utf-8",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        # A set removes duplicate currency codes appearing
        # across different exchange rate dates.
        return {
            row["currency"].strip().upper()
            for row in reader
        }


# ---------------------------------------------------------
# Currency availability validation
# ---------------------------------------------------------

def validate_currency_code(currency_code):
    """
    Determine whether a currency code is supported by the
    exchange rate dataset.

    Currency codes are normalized before checking dataset
    membership, allowing case-insensitive validation.

    Args:
        currency_code (str):
            Currency code supplied by the user.

    Returns:
        bool:
            True when the normalized currency code exists
            in the exchange rate dataset; otherwise, False.

    Examples:
        validate_currency_code("USD")
            Returns True when USD exists in the dataset.

        validate_currency_code("usd")
            Returns True when USD exists in the dataset.

        validate_currency_code("XYZ")
            Returns False when XYZ is unavailable.

        validate_currency_code(None)
            Returns False.

    Note:
        Common currency names and ambiguous currency references
        are resolved by the clarification component before
        currency availability validation.
    """

    # Normalize the currency reference before checking support.
    normalized_code = normalize_currency_code(
        currency_code
    )

    # Reject non-textual currency references.
    if normalized_code is None:
        return False

    # Validate against the authoritative exchange rate dataset.
    return normalized_code in get_supported_currencies()

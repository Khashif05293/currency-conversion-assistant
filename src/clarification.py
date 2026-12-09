"""
Currency Conversion Assistant - Group 25
Module 4: Conversational Clarification

Responsible for identifying missing conversion parameters,
resolving ambiguous currency names and generating
standardized clarification responses.
"""

from .validators import (
    normalize_currency_code,
    get_supported_currencies
)


# Mandatory conversion parameters
REQUIRED_FIELDS = (
    "amount",
    "from_currency",
    "to_currency"
)


# Currency names and their corresponding ISO codes
CURRENCY_ALIASES = {
    "uae dirham": "AED",
    "uae dirhams": "AED",
    "emirati dirham": "AED",
    "emirati dirhams": "AED",
    "us dollar": "USD",
    "us dollars": "USD",
    "american dollar": "USD",
    "american dollars": "USD",
    "indian rupee": "INR",
    "indian rupees": "INR",
    "euro": "EUR",
    "euros": "EUR",
    "british pound": "GBP",
    "british pounds": "GBP",
    "pound sterling": "GBP",
    "japanese yen": "JPY",
    "yen": "JPY",
    "australian dollar": "AUD",
    "australian dollars": "AUD",
    "canadian dollar": "CAD",
    "canadian dollars": "CAD",
    "swiss franc": "CHF",
    "swiss francs": "CHF",
    "chinese yuan": "CNY",
    "yuan": "CNY",
    "singapore dollar": "SGD",
    "singapore dollars": "SGD"
}


# Currency references that may have multiple meanings
AMBIGUOUS_CURRENCIES = {
    "dollar": ["USD", "AUD", "CAD", "SGD", "NZD", "HKD"],
    "dollars": ["USD", "AUD", "CAD", "SGD", "NZD", "HKD"],
    "$": ["USD", "AUD", "CAD", "SGD", "NZD", "HKD"],
    "pound": ["GBP", "EGP", "LBP"],
    "pounds": ["GBP", "EGP", "LBP"],
    "rupee": ["INR", "PKR", "NPR", "LKR"],
    "rupees": ["INR", "PKR", "NPR", "LKR"],
    "franc": ["CHF", "XAF", "XOF"],
    "francs": ["CHF", "XAF", "XOF"]
}


# Clarification questions for missing parameters
CLARIFICATION_QUESTIONS = {
    "amount": (
        "What amount would you like to convert?"
    ),
    "from_currency": (
        "Which currency would you like to convert from?"
    ),
    "to_currency": (
        "Which currency would you like to convert to?"
    )
}


def identify_missing_fields(data):
    """
    Identify missing mandatory conversion parameters.

    Args:
        data (dict): Current conversation state.

    Returns:
        list: Missing field names.
    """

    missing_fields = []

    for field in REQUIRED_FIELDS:

        value = data.get(field)

        if value is None:
            missing_fields.append(field)

        elif isinstance(value, str) and not value.strip():
            missing_fields.append(field)

    return missing_fields


def clarify_currency_name(currency_name):
    """
    Resolve currency codes and common currency names.

    Returns:
        dict: Standardized four-key response.
    """

    if not isinstance(currency_name, str):
        return {
            "status": "error",
            "message": "Please provide a valid currency.",
            "data": None,
            "error": "INVALID_CURRENCY"
        }

    currency_name = currency_name.strip().lower()

    supported = get_supported_currencies()

    # Handle missing currency input
    if not currency_name:
        return {
            "status": "clarification",
            "message": "Please specify a currency.",
            "data": None,
            "error": None
        }

    # Check for ambiguous currency references
    if currency_name in AMBIGUOUS_CURRENCIES:

        options = [
            code
            for code in AMBIGUOUS_CURRENCIES[currency_name]
            if code in supported
        ]

        if options:
            options_text = ", ".join(options)

            return {
                "status": "clarification",
                "message": (
                    f"Which currency do you mean? "
                    f"Supported options: {options_text}."
                ),
                "data": None,
                "error": None
            }

    # Resolve common currency names
    if currency_name in CURRENCY_ALIASES:
        currency_code = CURRENCY_ALIASES[currency_name]

    else:
        currency_code = normalize_currency_code(
            currency_name
        )

    # Check whether resolved currency is supported
    if currency_code in supported:

        return {
            "status": "success",
            "message": "Currency identified successfully",
            "data": {
                "currency_code": currency_code
            },
            "error": None
        }

    # Handle unsupported currencies
    return {
        "status": "error",
        "message": (
            f"Currency '{currency_name}' is not supported."
        ),
        "data": None,
        "error": "UNSUPPORTED_CURRENCY"
    }


def generate_clarification(missing_fields):
    """
    Generate a clarification question for the first
    missing conversion parameter.

    Returns:
        dict: Standardized four-key response.
    """

    if not missing_fields:

        return {
            "status": "success",
            "message": "All required information is available.",
            "data": None,
            "error": None
        }

    # Ask one question at a time
    field = missing_fields[0]

    question = CLARIFICATION_QUESTIONS.get(
        field,
        "Please provide the missing information."
    )

    return {
        "status": "clarification",
        "message": question,
        "data": None,
        "error": None
    }

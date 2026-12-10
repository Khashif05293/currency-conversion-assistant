
"""
Conversational Clarification
============================

Identifies missing conversion parameters, resolves currency
references, and generates standardized clarification responses
for the currency conversion assistant.

Responsibilities:
    - Identify missing mandatory conversion parameters.
    - Resolve common currency names into ISO currency codes.
    - Detect ambiguous currency names and symbols.
    - Filter currency options against the supported dataset.
    - Generate targeted clarification questions.
    - Return structured success, clarification, and error responses.

Design principles:
    - Deterministic currency name resolution.
    - Explicit clarification instead of unsupported assumptions.
    - Dataset-driven currency availability.
    - One clarification question at a time.
    - Consistent response interfaces across application components.

The clarification component delegates currency normalization
and supported currency retrieval to the validation module.
It does not perform exchange rate calculations or directly
modify conversation state.
"""

from .validators import (
    normalize_currency_code,
    get_supported_currencies
)


# ---------------------------------------------------------
# Required conversion parameters
# ---------------------------------------------------------

# The order determines which missing parameter is requested first.
# The exchange rate date is optional at this stage and is handled
# separately by the application controller.

REQUIRED_FIELDS = (
    "amount",
    "from_currency",
    "to_currency"
)


# ---------------------------------------------------------
# Currency name resolution
# ---------------------------------------------------------

# Map recognizable currency names to their corresponding
# ISO 4217 currency codes.
#
# Recognizing a currency name does not guarantee that the
# currency is available in the exchange rate dataset.
# Dataset availability is validated separately.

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


# ---------------------------------------------------------
# Ambiguous currency references
# ---------------------------------------------------------

# Some currency names and symbols are shared by multiple
# currencies. These references require explicit clarification
# rather than automatically selecting a currency.
#
# Only options available in the supported exchange rate
# dataset are presented to the user.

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


# ---------------------------------------------------------
# Clarification question templates
# ---------------------------------------------------------

# Centralized question templates provide consistent wording
# when requesting missing conversion information.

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


# ---------------------------------------------------------
# Missing information detection
# ---------------------------------------------------------

def identify_missing_fields(data):
    """
    Identify mandatory conversion parameters that are missing.

    A required field is considered missing when its value is
    None, an empty string, or a whitespace-only string.

    Args:
        data (dict):
            Current conversation state or extracted conversion
            parameters.

    Returns:
        list:
            Names of missing required fields in their defined
            clarification priority order.

            Returns an empty list when all required fields
            contain values.

    Example:
        Given the conversion parameters:

            {
                "amount": 100,
                "from_currency": "USD",
                "to_currency": None
            }

        The function returns:

            ["to_currency"]

    Note:
        This function checks whether information is present.
        It does not validate the correctness of supplied amounts
        or currency codes. Value validation is performed by the
        dedicated validation component.
    """

    missing_fields = []

    # Evaluate each mandatory field in clarification priority order.
    for field in REQUIRED_FIELDS:

        value = data.get(field)

        # Missing keys and explicitly unset values require clarification.
        if value is None:
            missing_fields.append(field)

        # Empty or whitespace-only strings are also treated as missing.
        elif isinstance(value, str) and not value.strip():
            missing_fields.append(field)

    return missing_fields


# ---------------------------------------------------------
# Currency name clarification
# ---------------------------------------------------------

def clarify_currency_name(currency_name):
    """
    Resolve a currency name, symbol, or code into a supported
    ISO currency code, or request clarification when necessary.

    Currency references are normalized before checking known
    aliases, ambiguous references, and supported currency codes.

    Args:
        currency_name (str):
            Currency reference supplied by the user, such as
            "USD", "US dollars", "rupees", or "$".

    Returns:
        dict:
            Standardized response containing four fields:

                status:
                    "success", "clarification", or "error".

                message:
                    Human-readable response or clarification question.

                data:
                    Resolved currency information when successful;
                    otherwise, None.

                error:
                    Machine-readable error identifier when applicable;
                    otherwise, None.

    Response behavior:
        - Invalid input types produce an INVALID_CURRENCY error.
        - Empty currency references request clarification.
        - Ambiguous references request explicit currency selection
          when supported options are available.
        - Recognized and supported currencies return their ISO codes.
        - Unavailable currencies produce an UNSUPPORTED_CURRENCY error.

    Example:
        Input:
            "US dollars"

        Output:
            {
                "status": "success",
                "message": "Currency identified successfully",
                "data": {
                    "currency_code": "USD"
                },
                "error": None
            }

    Note:
        Ambiguous currency references require confirmation even
        when only one supported option remains after filtering.
        This avoids silently assuming the user's intended currency.
    """

    # Reject non-textual currency references.
    if not isinstance(currency_name, str):
        return {
            "status": "error",
            "message": "Please provide a valid currency.",
            "data": None,
            "error": "INVALID_CURRENCY"
        }

    # Normalize whitespace and letter case for consistent matching.
    currency_name = currency_name.strip().lower()

    # Retrieve the currencies available in the local dataset.
    supported = get_supported_currencies()

    # Request clarification when no currency has been supplied.
    if not currency_name:
        return {
            "status": "clarification",
            "message": "Please specify a currency.",
            "data": None,
            "error": None
        }

    # Detect ambiguous currency names and symbols before
    # attempting direct currency code resolution.
    if currency_name in AMBIGUOUS_CURRENCIES:

        # Restrict clarification options to currencies available
        # in the supported exchange rate dataset.
        options = [
            code
            for code in AMBIGUOUS_CURRENCIES[currency_name]
            if code in supported
        ]

        if options:
            options_text = ", ".join(options)

            # Ask the user to explicitly select a supported currency.
            return {
                "status": "clarification",
                "message": (
                    f"Which currency do you mean? "
                    f"Supported options: {options_text}."
                ),
                "data": None,
                "error": None
            }

    # Resolve recognized currency names through the alias mapping.
    if currency_name in CURRENCY_ALIASES:
        currency_code = CURRENCY_ALIASES[currency_name]

    else:
        # Delegate direct currency code normalization to
        # the validation component.
        currency_code = normalize_currency_code(
            currency_name
        )

    # Confirm that the resolved currency is supported by
    # the exchange rate dataset.
    if currency_code in supported:

        return {
            "status": "success",
            "message": "Currency identified successfully",
            "data": {
                "currency_code": currency_code
            },
            "error": None
        }

    # Return a structured error when the requested currency
    # cannot be resolved to a supported currency code.
    return {
        "status": "error",
        "message": (
            f"Currency '{currency_name}' is not supported."
        ),
        "data": None,
        "error": "UNSUPPORTED_CURRENCY"
    }


# ---------------------------------------------------------
# Clarification response generation
# ---------------------------------------------------------

def generate_clarification(missing_fields):
    """
    Generate a targeted clarification question for the first
    missing conversion parameter.

    Asking one question at a time supports a focused multi-turn
    conversation and allows the user to provide missing
    information incrementally.

    Args:
        missing_fields (list):
            Ordered list of missing conversion parameter names.

    Returns:
        dict:
            Standardized four-field response containing status,
            message, data, and error.

            Returns a success response when no fields are missing.
            Otherwise, returns a clarification response containing
            the appropriate question.

    Example:
        Input:
            ["to_currency"]

        Output:
            {
                "status": "clarification",
                "message": (
                    "Which currency would you like to convert to?"
                ),
                "data": None,
                "error": None
            }

    Note:
        Conversation state updates and pending-field tracking
        are handled by the application controller and state
        management components.
    """

    # No clarification is necessary when all required
    # conversion information is available.
    if not missing_fields:

        return {
            "status": "success",
            "message": "All required information is available.",
            "data": None,
            "error": None
        }

    # Request the first missing parameter according to
    # the supplied clarification priority.
    field = missing_fields[0]

    # Retrieve the appropriate question template.
    # Use a generic question for an unrecognized field.
    question = CLARIFICATION_QUESTIONS.get(
        field,
        "Please provide the missing information."
    )

    # Return the standardized clarification response.
    return {
        "status": "clarification",
        "message": question,
        "data": None,
        "error": None
    }

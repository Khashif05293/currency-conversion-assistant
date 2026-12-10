
"""
Standardized Response Generation
================================

Provides centralized response generation, conversion request
validation, and JSON serialization for the currency conversion
assistant.

Responsibilities:
    - Generate standardized application responses.
    - Enforce a consistent four-field response contract.
    - Coordinate numerical amount validation.
    - Resolve currency names and ambiguous references.
    - Generate clarification responses for missing information.
    - Prepare normalized conversion parameters.
    - Format completed currency conversion results.
    - Validate and serialize JSON-compatible responses.

Design principles:
    - Consistent interfaces between application components.
    - Separation of validation, conversion, and presentation logic.
    - Centralized error message management.
    - Structured and machine-readable application responses.
    - Strict JSON serialization compatibility.

All standardized responses contain four fields:

    status:
        Indicates success, clarification, or error.

    message:
        Human-readable information for the user.

    data:
        Structured response payload when applicable.

    error:
        Machine-readable error identifier when applicable.

Currency conversion calculations and conversation state
management are handled by their dedicated components.
"""

import json

from .validators import (
    validate_amount,
    normalize_amount
)

from .clarification import (
    identify_missing_fields,
    clarify_currency_name,
    generate_clarification
)


# ---------------------------------------------------------
# Standardized response contract
# ---------------------------------------------------------

# Every standardized response must contain exactly these keys.

RESPONSE_KEYS = {
    "status",
    "message",
    "data",
    "error"
}


# Supported response outcomes.

VALID_STATUSES = {
    "success",
    "clarification",
    "error"
}


# ---------------------------------------------------------
# Standardized error messages
# ---------------------------------------------------------

# Map machine-readable error identifiers to user-friendly
# messages. Centralized definitions ensure consistent error
# communication across application components.

ERROR_MESSAGES = {
    "INVALID_AMOUNT": (
        "Please enter a positive amount."
    ),

    "INVALID_CURRENCY": (
        "Please provide a valid currency."
    ),

    "UNSUPPORTED_CURRENCY": (
        "The specified currency is not supported."
    ),

    "INVALID_INPUT": (
        "Please provide valid conversion information."
    ),

    "RATE_NOT_AVAILABLE": (
        "The exchange rate is not available "
        "for the requested currency pair."
    ),

    "INVALID_DATE": (
        "Please provide a valid exchange rate date."
    ),

    "INTERNAL_ERROR": (
        "Unable to process the request. "
        "Please try again."
    )
}


# ---------------------------------------------------------
# Core response generation
# ---------------------------------------------------------

def generate_response(
    status,
    message,
    data=None,
    error=None
):
    """
    Generate a standardized JSON-compatible response.

    Enforces the application response contract and ensures
    consistency between response status, data, and error fields.

    Args:
        status (str):
            Response outcome. Supported values are "success",
            "clarification", and "error".

        message (str):
            Human-readable response message.

        data (dict or None, optional):
            Structured response payload.

        error (str or None, optional):
            Machine-readable error identifier.

    Returns:
        dict:
            Standardized response containing status, message,
            data, and error.

    Raises:
        ValueError:
            If the response status is unsupported, the message
            is not a string, the data type is invalid, an error
            response lacks an error identifier, or the response
            contains non-finite numerical values.

        TypeError:
            If the supplied response contains values that
            cannot be serialized into JSON, or an unhashable
            status value is supplied.

        OverflowError:
            If JSON serialization encounters a numerical
            overflow.

    Response rules:
        - Successful responses may contain structured data.
        - Clarification responses contain no data or error code.
        - Error responses require a non-empty error identifier
          and contain no data.
        - Non-error responses have an error value of None.
    """

    # Validate the supported response outcome.
    if status not in VALID_STATUSES:
        raise ValueError("Invalid response status.")

    # Response messages must contain textual information.
    if not isinstance(message, str):
        raise ValueError("Message must be a string.")

    # Structured response payloads must be dictionaries.
    if data is not None and not isinstance(data, dict):
        raise ValueError("Data must be a dictionary or None.")

    # Error responses require an explicit error identifier
    # and must not contain a successful data payload.
    if status == "error":

        if not isinstance(error, str) or not error:
            raise ValueError("An error code is required.")

        data = None

    else:
        # Successful and clarification responses must not
        # contain an error identifier.
        error = None

    # Clarification responses request additional information
    # rather than returning a completed conversion payload.
    if status == "clarification":
        data = None

    # Construct the standardized four-field response.
    response = {
        "status": status,
        "message": message,
        "data": data,
        "error": error
    }

    # Verify JSON serialization compatibility and reject
    # non-standard numerical values such as NaN and Infinity.
    json.dumps(response, allow_nan=False)

    return response


# ---------------------------------------------------------
# Response generation helpers
# ---------------------------------------------------------

def generate_success_response(data):
    """
    Generate a successful input validation response.

    Args:
        data (dict):
            Normalized conversion parameters produced after
            successful input validation.

    Returns:
        dict:
            Standardized success response containing the
            validated conversion parameters.

    Note:
        This response indicates successful input validation,
        not completion of the currency conversion calculation.
    """

    return generate_response(
        status="success",
        message="Input validation successful",
        data=data,
        error=None
    )


def generate_clarification_response(message):
    """
    Generate a standardized clarification response.

    Used when additional user information is required before
    a conversion request can be completed.

    Args:
        message (str):
            Clarification question or instruction.

    Returns:
        dict:
            Standardized clarification response containing
            the supplied message and no data or error payload.
    """

    return generate_response(
        status="clarification",
        message=message,
        data=None,
        error=None
    )


def generate_error_response(error):
    """
    Generate a standardized error response.

    Resolves the supplied error identifier into a user-friendly
    message using the centralized error message mapping.

    Args:
        error (str):
            Machine-readable error identifier.

    Returns:
        dict:
            Standardized error response containing the error
            identifier and corresponding user-facing message.

    Note:
        Unrecognized error identifiers use a generic fallback
        message while preserving the original identifier.
    """

    # Retrieve the corresponding user-facing error message.
    message = ERROR_MESSAGES.get(
        error,
        "Unable to process the request."
    )

    return generate_response(
        status="error",
        message=message,
        data=None,
        error=error
    )


# ---------------------------------------------------------
# Response contract validation
# ---------------------------------------------------------

def validate_response_contract(response):
    """
    Verify that a response follows the standardized application
    response contract and can be serialized into strict JSON.

    Validation includes:
        - Response dictionary type.
        - Exact response field names.
        - Supported response status.
        - Textual response message.
        - Status-specific error requirements.
        - Status-specific data requirements.
        - JSON serialization compatibility.

    Args:
        response (dict):
            Application response to validate.

    Returns:
        bool:
            True when the response satisfies all contract
            requirements; otherwise, False.

    Note:
        The contract validates response structure and JSON
        compatibility. It does not independently verify the
        correctness of currency conversion calculations.
    """

    # Responses must use a dictionary-based structure.
    if not isinstance(response, dict):
        return False

    # Reject missing or unexpected response fields.
    if set(response.keys()) != RESPONSE_KEYS:
        return False

    status = response["status"]

    # Validate the response status type and supported values.
    if not isinstance(status, str):
        return False

    if status not in VALID_STATUSES:
        return False

    # Ensure that the user-facing message is textual.
    if not isinstance(response["message"], str):
        return False

    # Validate error-specific response requirements.
    if status == "error":

        if not isinstance(response["error"], str):
            return False

        if not response["error"]:
            return False

        if response["data"] is not None:
            return False

    else:

        # Non-error responses must not contain an error code.
        if response["error"] is not None:
            return False

    # Clarification responses must not contain a data payload.
    if status == "clarification":

        if response["data"] is not None:
            return False

    # Any available response data must use a dictionary.
    if response["data"] is not None:

        if not isinstance(response["data"], dict):
            return False

    # Verify strict JSON serialization compatibility.
    try:
        json.dumps(response, allow_nan=False)

    except (TypeError, ValueError, OverflowError):
        return False

    return True


# ---------------------------------------------------------
# Conversion request validation
# ---------------------------------------------------------

def validate_conversion_request(data):
    """
    Validate and normalize conversion request parameters.

    Coordinates numerical amount validation, currency name
    resolution, supported currency checks, and clarification
    generation before a conversion is performed.

    Processing workflow:
        1. Validate the request structure.
        2. Identify missing mandatory parameters.
        3. Validate any supplied conversion amount.
        4. Resolve and validate supplied currencies.
        5. Request clarification when information is missing.
        6. Prepare normalized conversion parameters.
        7. Return a standardized validation response.

    Args:
        data (dict):
            Extracted conversion parameters or conversation
            state containing:

                amount:
                    Numerical conversion amount.

                from_currency:
                    Source currency reference.

                to_currency:
                    Target currency reference.

                rate_date:
                    Optional exchange rate date.

    Returns:
        dict:
            Standardized response with one of three outcomes:

                success:
                    All mandatory conversion parameters have
                    been validated and normalized.

                clarification:
                    Additional information or currency
                    disambiguation is required.

                error:
                    Invalid or unsupported input was detected.

    Note:
        Supplied parameters are validated before requesting
        missing information. Currency name resolution may
        return a clarification response when a reference
        is ambiguous.

        Exchange rate date validation and actual rate
        availability checks are performed downstream.
        This function does not calculate conversion results
        or modify conversation state.
    """

    # Reject invalid request structures.
    if not isinstance(data, dict):
        return generate_error_response(
            "INVALID_INPUT"
        )

    # Determine which mandatory parameters are missing.
    missing_fields = identify_missing_fields(data)

    # Validate any conversion amount already supplied.
    # Missing amounts are handled through clarification.
    if "amount" not in missing_fields:

        if not validate_amount(data.get("amount")):
            return generate_error_response(
                "INVALID_AMOUNT"
            )

    resolved_currencies = {}

    # Resolve source and target currencies independently.
    for field in ("from_currency", "to_currency"):

        # Missing currency fields are handled later through
        # the clarification mechanism.
        if field in missing_fields:
            continue

        result = clarify_currency_name(data[field])

        # Propagate clarification or error responses before
        # proceeding with conversion request preparation.
        if result["status"] != "success":
            return result

        # Store the normalized, supported currency code.
        resolved_currencies[field] = (
            result["data"]["currency_code"]
        )

    # Request the next missing mandatory conversion parameter.
    if missing_fields:
        return generate_clarification(
            missing_fields
        )

    # Construct normalized conversion parameters for the
    # application controller and currency conversion engine.
    validated_data = {
        "amount": normalize_amount(data["amount"]),

        "from_currency": (
            resolved_currencies["from_currency"]
        ),

        "to_currency": (
            resolved_currencies["to_currency"]
        ),

        "rate_date": data.get("rate_date")
    }

    # Return successfully validated conversion parameters.
    return generate_success_response(
        validated_data
    )


# ---------------------------------------------------------
# JSON response serialization
# ---------------------------------------------------------

def serialize_response(response):
    """
    Serialize a validated application response into JSON.

    The response contract is checked before serialization
    to ensure consistent and interoperable application output.

    Args:
        response (dict):
            Standardized application response.

    Returns:
        str:
            Formatted JSON representation of the response.

    Raises:
        ValueError:
            If the response does not satisfy the standardized
            response contract.

    Serialization settings:
        - Four-space indentation for readability.
        - Unicode characters are preserved.
        - NaN and Infinity values are rejected.

    Note:
        This function can be used for integration testing,
        diagnostic output, and external JSON interfaces.
    """

    # Prevent serialization of invalid response structures.
    if not validate_response_contract(response):
        raise ValueError(
            "Response does not follow the JSON contract."
        )

    return json.dumps(
        response,
        indent=4,
        ensure_ascii=False,
        allow_nan=False
    )


# ---------------------------------------------------------
# Completed conversion response generation
# ---------------------------------------------------------

def generate_conversion_response(result):
    """
    Generate a user-friendly response for a successfully
    completed currency conversion.

    The response includes the original amount, source currency,
    converted amount, target currency, exchange rate, and
    applicable exchange rate date.

    Args:
        result (dict):
            Structured currency conversion result containing:

                amount:
                    Original conversion amount.

                from_currency:
                    Source currency code.

                converted_amount:
                    Calculated target currency amount.

                to_currency:
                    Target currency code.

                exchange_rate:
                    Applied source-to-target exchange rate.

                rate_date:
                    Date associated with the sample rate.

    Returns:
        dict:
            Standardized success response containing a
            human-readable conversion message and the
            complete structured conversion result.

    Raises:
        KeyError:
            If a required conversion result field is missing.

    Example:
        For a conversion of 100 USD to INR using a sample
        exchange rate of 85.75, the response message contains:

            100.0 USD = 8575.0 INR

            Exchange rate: 1 USD = 85.75 INR
            Rate date: 2026-12-02

    Note:
        This function formats an existing conversion result.
        Exchange rate retrieval, arithmetic, and monetary
        rounding are performed by the currency conversion
        components before response generation.
    """

    # Format the completed conversion and include the applied
    # exchange rate and its date for result transparency.
    message = (
        f"{result['amount']} "
        f"{result['from_currency']} = "
        f"{result['converted_amount']} "
        f"{result['to_currency']}\n\n"
        f"Exchange rate: 1 "
        f"{result['from_currency']} = "
        f"{result['exchange_rate']} "
        f"{result['to_currency']}\n"
        f"Rate date: {result['rate_date']}"
    )

    # Preserve the structured conversion result for downstream
    # presentation, session history, and integration testing.
    return generate_response(
        status="success",
        message=message,
        data=result,
        error=None
    )

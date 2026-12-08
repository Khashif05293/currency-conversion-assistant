"""
Currency Conversion Assistant - Group 25
Module 4: Standardized Response Generation

Responsible for generating consistent JSON-compatible
responses and coordinating input validation and
conversational clarification.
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


# Agreed JSON integration contract
RESPONSE_KEYS = {
    "status",
    "message",
    "data",
    "error"
}


VALID_STATUSES = {
    "success",
    "clarification",
    "error"
}


# Standardized error messages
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


def generate_response(
    status,
    message,
    data=None,
    error=None
):
    """
    Generate a standardized JSON-compatible response.

    All responses follow the four-key contract agreed
    by Group 25.
    """

    if status not in VALID_STATUSES:
        raise ValueError("Invalid response status.")

    if not isinstance(message, str):
        raise ValueError("Message must be a string.")

    if data is not None and not isinstance(data, dict):
        raise ValueError("Data must be a dictionary or None.")

    if status == "error":

        if not isinstance(error, str) or not error:
            raise ValueError("An error code is required.")

        data = None

    else:
        error = None

    if status == "clarification":
        data = None

    response = {
        "status": status,
        "message": message,
        "data": data,
        "error": error
    }

    # Ensure strict JSON serialization compatibility.
    json.dumps(response, allow_nan=False)

    return response


def generate_success_response(data):
    """
    Generate a successful input validation response.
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

    Retains the function signature agreed by Group 25.
    """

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


def validate_response_contract(response):
    """
    Verify that a response follows the agreed
    JSON integration contract.
    """

    if not isinstance(response, dict):
        return False

    if set(response.keys()) != RESPONSE_KEYS:
        return False

    status = response["status"]

    if not isinstance(status, str):
        return False

    if status not in VALID_STATUSES:
        return False

    if not isinstance(response["message"], str):
        return False

    if status == "error":

        if not isinstance(response["error"], str):
            return False

        if not response["error"]:
            return False

        if response["data"] is not None:
            return False

    else:

        if response["error"] is not None:
            return False

    if status == "clarification":

        if response["data"] is not None:
            return False

    if response["data"] is not None:

        if not isinstance(response["data"], dict):
            return False

    try:
        json.dumps(response, allow_nan=False)

    except (TypeError, ValueError, OverflowError):
        return False

    return True


def validate_conversion_request(data):
    """
    Main entry point for Module 4.

    Receives conversation data from Module 1,
    validates the conversion parameters and returns
    a standardized response to Module 3.
    """

    if not isinstance(data, dict):
        return generate_error_response(
            "INVALID_INPUT"
        )

    # Identify missing mandatory information.
    missing_fields = identify_missing_fields(data)

    # Validate any amount already provided.
    if "amount" not in missing_fields:

        if not validate_amount(data.get("amount")):
            return generate_error_response(
                "INVALID_AMOUNT"
            )

    resolved_currencies = {}

    # Resolve and validate currencies already provided.
    for field in ("from_currency", "to_currency"):

        if field in missing_fields:
            continue

        result = clarify_currency_name(data[field])

        if result["status"] != "success":
            return result

        resolved_currencies[field] = (
            result["data"]["currency_code"]
        )

    # Request missing conversion parameters.
    if missing_fields:
        return generate_clarification(
            missing_fields
        )

    # Prepare normalized conversion parameters.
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

    # Return validated data to the application controller.
    return generate_success_response(
        validated_data
    )


def serialize_response(response):
    """
    Convert a validated Python dictionary into JSON.
    """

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


def generate_conversion_response(result):
    """
    Generate a user-friendly response for a completed
    currency conversion.
    """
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

    return generate_response(
        status="success",
        message=message,
        data=result,
        error=None
    )

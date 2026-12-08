
"""
Application Controller

Responsibilities:
1. Coordinate the conversation manager.
2. Coordinate clarification and validation.
3. Invoke the currency conversion engine.
4. Maintain session-based conversation context.
5. Return a consistent response structure to the Streamlit UI.

"""

from __future__ import annotations

import importlib
import logging
from datetime import date
from typing import Any, Optional


# ---------------------------------------------------------
# Logging configuration
# ---------------------------------------------------------

logger = logging.getLogger(__name__)

if not logger.handlers:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(name)s - %(message)s"
    )


# ---------------------------------------------------------
# Standard application response
# ---------------------------------------------------------

def make_response(
    status: str,
    message: str,
    data: Optional[dict] = None,
    error: Optional[str] = None
) -> dict:
    """
    Create a consistent response for the Streamlit interface.

    Status values:
        success       - Conversion completed.
        clarification - More information is required.
        error         - Invalid input or processing failure.
    """
    return {
        "status": status,
        "message": message,
        "data": data,
        "error": error
    }


# ---------------------------------------------------------
# Module loading
# ---------------------------------------------------------

def _load_module(module_name: str):
    """
    Load a project module without making the controller
    dependent on modules that are still under development.
    """
    try:
        return importlib.import_module(f"src.{module_name}")
    except ImportError as exc:
        logger.warning(
            "Could not load module '%s': %s",
            module_name,
            exc
        )
        return None


def initialize_application() -> dict:
    """
    Initialize the application and load the backend modules.

    Returns:
        Dictionary containing application status and modules.
    """
    modules = {
        "conversation_manager": _load_module("conversation_manager"),
        "state_manager": _load_module("state_manager"),
        "currency_engine": _load_module("currency_engine"),
        "clarification": _load_module("clarification"),
        "validators": _load_module("validators"),
        "response_generator": _load_module("response_generator")
    }

    available = [
        name for name, module in modules.items()
        if module is not None
    ]

    logger.info(
        "Application initialized. Available modules: %s",
        available
    )

    return {
        "status": "success",
        "modules": modules,
        "available_modules": available
    }


# ---------------------------------------------------------
# Backend function resolution
# ---------------------------------------------------------

def _get_function(module: Any, function_names: tuple):
    """
    Find the first available function from a list of
    supported function names.
    """
    if module is None:
        return None

    for name in function_names:
        function = getattr(module, name, None)

        if callable(function):
            return function

    return None


def _get_state(session_id: str, modules: dict) -> dict:
    """
    Retrieve the conversation state using Member 1's module.
    """
    conversation = modules.get("conversation_manager")
    state_module = modules.get("state_manager")

    function = _get_function(
        conversation,
        ("get_state",)
    )

    if function is None:
        function = _get_function(
            state_module,
            ("get_state",)
        )

    if function is None:
        raise RuntimeError(
            "Conversation state function is unavailable. "
            "Member 1 must implement get_state(session_id)."
        )

    state = function(session_id)

    if not isinstance(state, dict):
        raise TypeError(
            "get_state() must return a dictionary."
        )

    return state


# ---------------------------------------------------------
# State updates
# ---------------------------------------------------------

def _update_state(
    session_id: str,
    updates: dict,
    modules: dict
) -> None:
    """
    Update conversation state through Member 1's module.
    """
    conversation = modules.get("conversation_manager")
    state_module = modules.get("state_manager")

    function = _get_function(
        conversation,
        ("update_state",)
    )

    if function is None:
        function = _get_function(
            state_module,
            ("update_state",)
        )

    if function is None:
        raise RuntimeError(
            "Conversation update function is unavailable. "
            "Member 1 must implement update_state(session_id, updates)."
        )

    function(session_id, updates)


# ---------------------------------------------------------
# Input validation
# ---------------------------------------------------------

def _validate_amount(amount: Any, modules: dict) -> Optional[str]:
    """
    Validate the amount using Member 4's validation module.

    Returns:
        None if valid, otherwise an error message.
    """
    validators = modules.get("validators")

    function = _get_function(
        validators,
        ("validate_amount",)
    )

    if function is not None:
        result = function(amount)

        if isinstance(result, bool):
            return None if result else "Please enter a valid positive amount."

        if isinstance(result, str):
            return None if result.lower() in ("valid", "true", "success") else result

        if isinstance(result, tuple):
            valid, *details = result
            return None if valid else (
                str(details[0]) if details else "Invalid amount."
            )

        if isinstance(result, dict):
            if result.get("valid", result.get("is_valid", False)):
                return None
            return result.get("message", "Invalid amount.")

        if result is None:
            return "The amount validator returned no result."

    # Basic safety check if the validation module is not yet ready.
    try:
        numeric_amount = float(amount)

        if numeric_amount <= 0:
            return "Please enter an amount greater than zero."

    except (TypeError, ValueError):
        return "Please enter a valid numeric amount."

    return None


# ---------------------------------------------------------
# Clarification handling
# ---------------------------------------------------------

def _identify_missing_fields(data: dict, modules: dict) -> list:
    """
    Identify missing information using Member 4's module.
    """
    clarification = modules.get("clarification")

    function = _get_function(
        clarification,
        ("identify_missing_fields",)
    )

    if function is not None:
        result = function(data)

        if isinstance(result, list):
            return result

        if isinstance(result, tuple):
            return list(result)

        if isinstance(result, dict):
            return result.get("missing_fields", [])

    # Required-field fallback for incomplete integrations.
    required_fields = (
        "amount",
        "from_currency",
        "to_currency"
    )

    return [
        field for field in required_fields
        if data.get(field) is None
        or data.get(field) == ""
    ]


def _generate_clarification(
    missing_fields: list,
    modules: dict
) -> str:
    """
    Generate a clarification question through Member 4.
    """
    clarification = modules.get("clarification")

    function = _get_function(
        clarification,
        ("generate_clarification",)
    )

    if function is not None:
        result = function(missing_fields)

        if isinstance(result, str):
            return result

    questions = {
        "amount": "What amount would you like to convert?",
        "from_currency": "Which currency are you converting from?",
        "to_currency": "Which currency would you like to convert to?"
    }

    return " ".join(
        questions.get(field, f"Please provide {field}.")
        for field in missing_fields
    )


# ---------------------------------------------------------
# Currency conversion
# ---------------------------------------------------------

def _perform_conversion(
    amount: float,
    from_currency: str,
    to_currency: str,
    rate_date: str,
    modules: dict
) -> dict:
    """
    Invoke Member 2's currency conversion engine.

    Expected interface:
        convert_currency(amount, from_currency, to_currency, date)

    Expected output:
        Dictionary containing the conversion details.
    """
    engine = modules.get("currency_engine")

    function = _get_function(
        engine,
        ("convert_currency",)
    )

    if function is None:
        raise RuntimeError(
            "Currency conversion engine is unavailable. "
            "Member 2 must implement convert_currency()."
        )

    result = function(
        amount,
        from_currency,
        to_currency,
        rate_date
    )

    if not isinstance(result, dict):
        raise TypeError(
            "convert_currency() must return a dictionary."
        )

    return result


# ---------------------------------------------------------
# Response generation
# ---------------------------------------------------------

def _generate_success_message(
    result: dict,
    modules: dict
) -> str:
    """
    Format a successful conversion response.
    """
    generator = modules.get("response_generator")

    function = _get_function(
        generator,
        ("generate_response", "generate_success_response")
    )

    if function is not None:
        try:
            message = function(result)

            if isinstance(message, str):
                return message
        except Exception:
            logger.exception("Response generator failed.")

    amount = result.get("amount", "")
    source = result.get("from_currency", "")
    target = result.get("to_currency", "")
    converted = result.get("converted_amount", "")
    rate = result.get("exchange_rate", "")
    rate_date = result.get("rate_date", "")

    return (
        f"{amount} {source} = {converted} {target}\n\n"
        f"Exchange rate: 1 {source} = {rate} {target}\n"
        f"Rate date: {rate_date}"
    )


# ---------------------------------------------------------
# Main application controller
# ---------------------------------------------------------

def process_user_message(
    message: str,
    session_id: str,
    application: Optional[dict] = None
) -> dict:
    """
    Process one user message and coordinate all backend modules.

    Args:
        message: User's message.
        session_id: Unique identifier for the conversation.
        application: Optional initialized application object.

    Returns:
        Standardized response dictionary.
    """
    try:
        # 1. Validate basic message input.
        if not isinstance(message, str) or not message.strip():
            return make_response(
                "error",
                "Please enter a message.",
                error="EMPTY_MESSAGE"
            )

        if not isinstance(session_id, str) or not session_id.strip():
            return make_response(
                "error",
                "Invalid conversation session.",
                error="INVALID_SESSION"
            )

        # 2. Load application modules.
        if application is None:
            application = initialize_application()

        modules = application["modules"]

        # 3. Retrieve existing conversation state.
        state = _get_state(session_id, modules)

        # 4. Process follow-up messages through Member 1.
        conversation = modules.get("conversation_manager")

        followup_function = _get_function(
            conversation,
            ("process_followup",)
        )

        if followup_function is None:
            raise RuntimeError(
                "Member 1 must implement process_followup(message, state)."
            )

        # Reject explicitly supplied non-positive amounts.
        if conversation._detect_non_positive_amount(
            message.strip()
        ):
            return modules[
                "response_generator"
            ].generate_error_response("INVALID_AMOUNT")

        # Normalize recognized multi-word currency names.
        import re

        normalized_message = message.strip()

        currency_aliases = modules[
            "clarification"
        ].CURRENCY_ALIASES

        multiword_aliases = sorted(
            [
                (alias, code)
                for alias, code in currency_aliases.items()
                if " " in alias
            ],
            key=lambda item: len(item[0]),
            reverse=True
        )

        for alias, code in multiword_aliases:
            pattern = (
                r"(?<!\w)"
                + re.escape(alias)
                + r"(?!\w)"
            )

            normalized_message = re.sub(
                pattern,
                code,
                normalized_message,
                flags=re.IGNORECASE
            )

        # Validate explicitly supplied conversion amounts.
        amount_match = re.fullmatch(
            r"(?:convert\s+)?"
            r"(?P<amount>\S+)\s+"
            r"[A-Za-z$€£₹¥]{1,15}\s+"
            r"(?:to|in|into|->)\s*"
            r"[A-Za-z$€£₹¥]{1,15}"
            r"(?:\s+.*)?",
            normalized_message,
            flags=re.IGNORECASE
        )

        if amount_match and not re.fullmatch(
            r"(?:convert\s+)?"
            r"[A-Za-z$€£₹¥]{1,15}\s+"
            r"(?:to|in|into|->)\s*"
            r"[A-Za-z$€£₹¥]{1,15}",
            normalized_message,
            flags=re.IGNORECASE
        ):
            raw_amount = amount_match.group("amount")

            if not modules["validators"].validate_amount(
                raw_amount
            ):
                return modules[
                    "response_generator"
                ].generate_error_response("INVALID_AMOUNT")

        conversation_data = followup_function(
            normalized_message,
            state
        )

        if not isinstance(conversation_data, dict):
            raise TypeError(
                "process_followup() must return a dictionary."
            )

        # 5. Merge extracted conversation information with
        # existing state. New values take precedence.
        combined_data = {**state, **conversation_data}

        # 6. Validate and clarify through Module 4.
        generator = modules["response_generator"]
        clarification = modules["clarification"]
        state_module = modules["state_manager"]

        validation = generator.validate_conversion_request(
            combined_data
        )

        if validation["status"] == "clarification":
            pending_field = None

            for field in ("from_currency", "to_currency"):
                value = combined_data.get(field)

                if value:
                    resolution = clarification.clarify_currency_name(
                        value
                    )

                    if resolution["status"] == "clarification":
                        pending_field = field
                        break

            if pending_field is None:
                missing = clarification.identify_missing_fields(
                    combined_data
                )

                if missing:
                    pending_field = missing[0]

            combined_data["pending_field"] = pending_field

            _update_state(
                session_id, combined_data, modules
            )

            return validation

        if validation["status"] == "error":
            return validation

        # 7. Retrieve normalized conversion parameters.
        validated = validation["data"]

        amount = validated["amount"]
        from_currency = validated["from_currency"]
        to_currency = validated["to_currency"]

        # 8. Select the latest sample date if unspecified.
        import csv
        from pathlib import Path

        dataset = (
            Path(__file__).resolve().parent.parent
            / "data"
            / "exchange_rates.csv"
        )

        rate_date = validated.get("rate_date")

        if not rate_date:
            with dataset.open(
                encoding="utf-8", newline=""
            ) as file:
                rate_date = max(
                    row["date"]
                    for row in csv.DictReader(file)
                )

        # 9. Perform currency conversion.
        result = _perform_conversion(
            amount,
            from_currency,
            to_currency,
            rate_date,
            modules
        )

        # 10. Update supported conversation fields only.
        _update_state(
            session_id,
            {
                "amount": amount,
                "from_currency": from_currency,
                "to_currency": to_currency,
                "rate_date": rate_date
            },
            modules
        )

        state_module.clear_pending_field(session_id)
        state_module.save_conversion(session_id, result)

        # 11. Generate the final Module 4 response.
        return generator.generate_conversion_response(result)

    except ValueError as exc:
        logger.warning("Invalid conversion input: %s", exc)

        return make_response(
            "error",
            str(exc),
            error="INVALID_INPUT"
        )

    except Exception:
        logger.exception(
            "Unexpected error while processing user message."
        )

        return make_response(
            "error",
            "Sorry, something went wrong while processing "
            "your conversion. Please try again.",
            error="PROCESSING_ERROR"
        )


# ---------------------------------------------------------
# Conversation reset
# ---------------------------------------------------------

def reset_application_session(
    session_id: str,
    application: Optional[dict] = None
) -> dict:
    """
    Reset a conversation using Member 1's state management.
    """
    try:
        if application is None:
            application = initialize_application()

        modules = application["modules"]

        conversation = modules.get("conversation_manager")
        state_module = modules.get("state_manager")

        function = _get_function(
            conversation,
            ("reset_state",)
        )

        if function is None:
            function = _get_function(
                state_module,
                ("reset_state",)
            )

        if function is None:
            raise RuntimeError(
                "Member 1 must implement reset_state(session_id)."
            )

        function(session_id)

        logger.info(
            "Conversation reset for session %s",
            session_id
        )

        return make_response(
            "success",
            "Your conversation has been reset."
        )

    except Exception:
        logger.exception("Failed to reset conversation.")

        return make_response(
            "error",
            "Unable to reset the conversation.",
            error="RESET_ERROR"
        )

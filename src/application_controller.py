
"""
Application Controller
======================

Central orchestration layer for the Currency Conversion Assistant.

This module coordinates natural-language processing, conversation
state management, clarification, validation, currency conversion,
and response generation.

Responsibilities:
    - Initialize and coordinate backend components.
    - Process natural-language conversion requests.
    - Maintain session-specific conversation context.
    - Handle missing and ambiguous conversion parameters.
    - Coordinate input validation and currency conversion.
    - Handle greetings and conversation reset requests.
    - Maintain conversation and conversion history.
    - Generate standardized application responses.
    - Handle application-level errors.

Design principles:
    - Separation of presentation and business logic.
    - Modular architecture with well-defined interfaces.
    - Session-based conversation state isolation.
    - Deterministic conversion using dated sample exchange rates.
    - Consistent response structures across application components.
    - Graceful error handling and application logging.
"""

from __future__ import annotations

import csv
import importlib
import logging
import math
import re

from pathlib import Path
from typing import Any, Optional


# ---------------------------------------------------------
# Logging configuration
# ---------------------------------------------------------

logger = logging.getLogger(__name__)


# ---------------------------------------------------------
# Application configuration
# ---------------------------------------------------------

DATASET_PATH = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "exchange_rates.csv"
)

GREETING_MESSAGES = frozenset({
    "hi",
    "hello",
    "hey",
    "good morning",
    "good afternoon",
    "good evening"
})

RESET_MESSAGES = frozenset({
    "reset",
    "reset conversation",
    "clear conversation",
    "new conversation",
    "start over",
    "restart"
})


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
    Create a standardized application response.

    Args:
        status: Processing status of the request.
        message: User-facing response message.
        data: Optional structured response data.
        error: Optional application error code.

    Returns:
        Dictionary containing status, message, data, and error.

    Supported status values:
        success: Request completed successfully.
        clarification: Additional information is required.
        error: Invalid input or processing failure.
    """

    return {
        "status": status,
        "message": message,
        "data": data,
        "error": error
    }


# ---------------------------------------------------------
# Backend module initialization
# ---------------------------------------------------------

def _load_module(module_name: str):
    """
    Dynamically import a backend application module.

    Args:
        module_name: Name of the module within the src package.

    Returns:
        Imported module, or None if the module cannot be loaded.
    """

    try:
        return importlib.import_module(
            f"src.{module_name}"
        )

    except ImportError as exc:
        logger.error(
            "Could not load module '%s': %s",
            module_name,
            exc
        )

        return None


def initialize_application() -> dict:
    """
    Initialize the application and load backend components.

    Returns:
        Dictionary containing application status, loaded modules,
        and the names of available modules.

    Dynamic module loading keeps initialization separate from
    the request-processing pipeline.
    """

    modules = {
        "conversation_manager": _load_module(
            "conversation_manager"
        ),
        "state_manager": _load_module(
            "state_manager"
        ),
        "currency_engine": _load_module(
            "currency_engine"
        ),
        "clarification": _load_module(
            "clarification"
        ),
        "validators": _load_module(
            "validators"
        ),
        "response_generator": _load_module(
            "response_generator"
        )
    }

    available = [
        name
        for name, module in modules.items()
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

def _get_function(
    module: Any,
    function_names: tuple
):
    """
    Retrieve the first callable function matching the supplied names.

    Args:
        module: Backend module to inspect.
        function_names: Candidate function names.

    Returns:
        Matching callable, or None if no function is available.
    """

    if module is None:
        return None

    for name in function_names:
        function = getattr(module, name, None)

        if callable(function):
            return function

    return None


# ---------------------------------------------------------
# Conversation state retrieval
# ---------------------------------------------------------

def _get_state(
    session_id: str,
    modules: dict
) -> dict:
    """
    Retrieve the state associated with a conversation session.

    Args:
        session_id: Unique conversation identifier.
        modules: Initialized backend modules.

    Returns:
        Dictionary containing the current conversation state.

    Raises:
        RuntimeError: If the state interface is unavailable.
        TypeError: If the returned state is not a dictionary.
    """

    conversation = modules.get(
        "conversation_manager"
    )

    state_module = modules.get(
        "state_manager"
    )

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
            "Conversation state interface is unavailable."
        )

    state = function(session_id)

    if not isinstance(state, dict):
        raise TypeError(
            "get_state() must return a dictionary."
        )

    return state


# ---------------------------------------------------------
# Conversation state updates
# ---------------------------------------------------------

def _update_state(
    session_id: str,
    updates: dict,
    modules: dict
) -> None:
    """
    Update the state associated with a conversation session.

    Args:
        session_id: Unique conversation identifier.
        updates: State fields and their updated values.
        modules: Initialized backend modules.

    Raises:
        RuntimeError: If the state update interface is unavailable.
    """

    conversation = modules.get(
        "conversation_manager"
    )

    state_module = modules.get(
        "state_manager"
    )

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
            "Conversation state update interface is unavailable."
        )

    function(
        session_id,
        updates
    )


# ---------------------------------------------------------
# Amount validation
# ---------------------------------------------------------

def _validate_amount(
    amount: Any,
    modules: dict
) -> Optional[str]:
    """
    Validate a conversion amount.

    Args:
        amount: Amount supplied by the user.
        modules: Initialized backend modules.

    Returns:
        None if the amount is valid, otherwise an error message.
    """

    validators = modules.get(
        "validators"
    )

    function = _get_function(
        validators,
        ("validate_amount",)
    )

    if function is not None:
        result = function(amount)

        if isinstance(result, bool):
            return (
                None
                if result
                else "Please enter a valid positive amount."
            )

        if isinstance(result, str):
            return (
                None
                if result.lower() in (
                    "valid",
                    "true",
                    "success"
                )
                else result
            )

        if isinstance(result, tuple):
            valid, *details = result

            return None if valid else (
                str(details[0])
                if details
                else "Invalid amount."
            )

        if isinstance(result, dict):
            if result.get(
                "valid",
                result.get("is_valid", False)
            ):
                return None

            return result.get(
                "message",
                "Invalid amount."
            )

        if result is None:
            return "Amount validation could not be completed."

    # Reject non-numeric, non-finite, and non-positive values.
    try:
        numeric_amount = float(amount)

        if (
            not math.isfinite(numeric_amount)
            or numeric_amount <= 0
        ):
            return "Please enter a finite amount greater than zero."

    except (TypeError, ValueError, OverflowError):
        return "Please enter a valid numeric amount."

    return None


# ---------------------------------------------------------
# Clarification handling
# ---------------------------------------------------------

def _identify_missing_fields(
    data: dict,
    modules: dict
) -> list:
    """
    Identify required conversion parameters that are missing.

    Args:
        data: Extracted and previously stored conversion parameters.
        modules: Initialized backend modules.

    Returns:
        List of missing conversion field names.
    """

    clarification = modules.get(
        "clarification"
    )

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
            return result.get(
                "missing_fields",
                []
            )

    required_fields = (
        "amount",
        "from_currency",
        "to_currency"
    )

    return [
        field
        for field in required_fields
        if data.get(field) is None
        or data.get(field) == ""
    ]


def _generate_clarification(
    missing_fields: list,
    modules: dict
) -> str:
    """
    Generate clarification questions for missing parameters.

    Args:
        missing_fields: Required fields that have not been supplied.
        modules: Initialized backend modules.

    Returns:
        User-facing clarification message.
    """

    clarification = modules.get(
        "clarification"
    )

    function = _get_function(
        clarification,
        ("generate_clarification",)
    )

    if function is not None:
        result = function(missing_fields)

        if isinstance(result, str):
            return result

    questions = {
        "amount": (
            "What amount would you like to convert?"
        ),
        "from_currency": (
            "Which currency are you converting from?"
        ),
        "to_currency": (
            "Which currency would you like to convert to?"
        )
    }

    return " ".join(
        questions.get(
            field,
            f"Please provide {field}."
        )
        for field in missing_fields
    )


# ---------------------------------------------------------
# Exchange rate date selection
# ---------------------------------------------------------

def _get_latest_rate_date() -> str:
    """
    Retrieve the latest available date from the sample rate dataset.

    The application uses the latest available sample date rather
    than the current system date to ensure reproducible results.

    Returns:
        Latest available rate date in YYYY-MM-DD format.

    Raises:
        OSError: If the dataset cannot be accessed.
        ValueError: If the dataset contains no rate dates.
    """

    with DATASET_PATH.open(
        encoding="utf-8",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        available_dates = [
            row["date"]
            for row in reader
            if row.get("date")
        ]

    if not available_dates:
        raise ValueError(
            "No exchange rate dates are available."
        )

    return max(available_dates)


# ---------------------------------------------------------
# Currency alias normalization
# ---------------------------------------------------------

def _normalize_currency_aliases(
    message: str,
    modules: dict
) -> str:
    """
    Normalize recognized multi-word currency aliases.

    Longer aliases are processed first to prevent partial
    replacement of currency names.

    Args:
        message: Original user message.
        modules: Initialized backend modules.

    Returns:
        Message containing normalized currency aliases.
    """

    normalized_message = message.strip()

    clarification = modules[
        "clarification"
    ]

    currency_aliases = clarification.CURRENCY_ALIASES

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

    return normalized_message


# ---------------------------------------------------------
# Currency conversion engine integration
# ---------------------------------------------------------

def _perform_conversion(
    amount: float,
    from_currency: str,
    to_currency: str,
    rate_date: str,
    modules: dict
) -> dict:
    """
    Execute a currency conversion through the conversion engine.

    Financial calculations are delegated to the currency engine
    to avoid duplicating business logic in the controller.

    Args:
        amount: Original conversion amount.
        from_currency: Source currency code.
        to_currency: Target currency code.
        rate_date: Applicable exchange rate date.
        modules: Initialized backend modules.

    Returns:
        Dictionary containing the conversion result.

    Raises:
        RuntimeError: If the conversion interface is unavailable.
        TypeError: If the engine returns an invalid response type.
    """

    engine = modules.get(
        "currency_engine"
    )

    function = _get_function(
        engine,
        ("convert_currency",)
    )

    if function is None:
        raise RuntimeError(
            "Currency conversion engine is unavailable."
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
# Response formatting
# ---------------------------------------------------------

def _generate_success_message(
    result: dict,
    modules: dict
) -> str:
    """
    Format a successful currency conversion response.

    Args:
        result: Structured currency conversion result.
        modules: Initialized backend modules.

    Returns:
        Formatted conversion message.
    """

    generator = modules.get(
        "response_generator"
    )

    function = _get_function(
        generator,
        (
            "generate_response",
            "generate_success_response"
        )
    )

    if function is not None:
        try:
            message = function(result)

            if isinstance(message, str):
                return message

        except Exception:
            logger.exception(
                "Response formatting failed."
            )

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
# Conversation command handling
# ---------------------------------------------------------

def _normalize_command(message: str) -> str:
    """
    Normalize a message for conversational command matching.

    Args:
        message: Original user message.

    Returns:
        Lowercase message with normalized whitespace and
        trailing sentence punctuation removed.
    """

    return " ".join(
        message.strip()
        .rstrip(".!?")
        .lower()
        .split()
    )


def _is_reset_command(
    message: str,
    modules: dict
) -> bool:
    """
    Determine whether the user requested a conversation reset.

    Args:
        message: Original user message.
        modules: Initialized backend modules.

    Returns:
        True if the message represents a reset request.
    """

    if _normalize_command(message) in RESET_MESSAGES:
        return True

    conversation = modules.get(
        "conversation_manager"
    )

    function = _get_function(
        conversation,
        ("_is_reset_request",)
    )

    if function is not None:
        return bool(function(message))

    return False


# ---------------------------------------------------------
# Conversation history
# ---------------------------------------------------------

def _record_message(
    session_id: str,
    role: str,
    message: str,
    modules: dict
) -> None:
    """
    Record a conversation turn in the session history.

    Args:
        session_id: Unique conversation identifier.
        role: Message author, either user or assistant.
        message: Conversation message content.
        modules: Initialized backend modules.
    """

    state_module = modules.get(
        "state_manager"
    )

    function = _get_function(
        state_module,
        ("add_message",)
    )

    if function is None:
        logger.warning(
            "Conversation history interface is unavailable."
        )
        return

    function(
        session_id,
        role,
        message
    )


# ---------------------------------------------------------
# Currency conversion processing pipeline
# ---------------------------------------------------------

def _process_conversion_message(
    message: str,
    session_id: str,
    application: Optional[dict] = None
) -> dict:
    """
    Process a currency conversion request.

    Processing stages:
        1. Validate the message and session identifier.
        2. Retrieve existing conversation state.
        3. Normalize recognized currency aliases.
        4. Validate explicitly supplied amounts.
        5. Extract conversion parameters.
        6. Merge extracted information with conversation context.
        7. Validate and clarify conversion parameters.
        8. Select the applicable exchange rate date.
        9. Execute the currency conversion.
        10. Update conversation state and conversion history.
        11. Generate the final application response.

    Args:
        message: Natural-language conversion request.
        session_id: Unique conversation identifier.
        application: Optional initialized application object.

    Returns:
        Standardized application response dictionary.
    """

    try:

        # Validate the incoming message.
        if not isinstance(message, str) or not message.strip():
            return make_response(
                "error",
                "Please enter a message.",
                error="EMPTY_MESSAGE"
            )

        # Validate the conversation session identifier.
        if (
            not isinstance(session_id, str)
            or not session_id.strip()
        ):
            return make_response(
                "error",
                "Invalid conversation session.",
                error="INVALID_SESSION"
            )

        # Initialize backend components when required.
        if application is None:
            application = initialize_application()

        modules = application["modules"]

        conversation = modules.get(
            "conversation_manager"
        )

        generator = modules[
            "response_generator"
        ]

        clarification = modules[
            "clarification"
        ]

        state_module = modules[
            "state_manager"
        ]

        # Retrieve the existing session context.
        state = _get_state(
            session_id,
            modules
        )

        followup_function = _get_function(
            conversation,
            ("process_followup",)
        )

        if followup_function is None:
            raise RuntimeError(
                "Conversation processing interface is unavailable."
            )

        # Reject explicitly supplied non-positive amounts.
        detect_non_positive = _get_function(
            conversation,
            ("_detect_non_positive_amount",)
        )

        if (
            detect_non_positive is not None
            and detect_non_positive(message.strip())
        ):
            return generator.generate_error_response(
                "INVALID_AMOUNT"
            )

        # Normalize recognized multi-word currency names.
        normalized_message = _normalize_currency_aliases(
            message,
            modules
        )

        # Identify explicitly supplied conversion amounts.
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

        # Currency-only requests should trigger clarification
        # rather than invalid amount errors.
        currency_only_match = re.fullmatch(
            r"(?:convert\s+)?"
            r"[A-Za-z$€£₹¥]{1,15}\s+"
            r"(?:to|in|into|->)\s*"
            r"[A-Za-z$€£₹¥]{1,15}",
            normalized_message,
            flags=re.IGNORECASE
        )

        if amount_match and not currency_only_match:
            raw_amount = amount_match.group(
                "amount"
            )

            amount_error = _validate_amount(
                raw_amount,
                modules
            )

            if amount_error is not None:
                return generator.generate_error_response(
                    "INVALID_AMOUNT"
                )

        # Extract new information from the current message.
        conversation_data = followup_function(
            normalized_message,
            state
        )

        if not isinstance(conversation_data, dict):
            raise TypeError(
                "process_followup() must return a dictionary."
            )

        # An empty extraction must not trigger a conversion
        # using previously stored parameters.
        if not conversation_data:
            return make_response(
                "error",
                "I can help with currency conversions. "
                "Try 'Convert 100 USD to INR'.",
                error="UNKNOWN_REQUEST"
            )

        # Newly extracted values take precedence over
        # previously stored conversion parameters.
        combined_data = {
            **state,
            **conversation_data
        }

        # Validate and resolve conversion parameters.
        validation = generator.validate_conversion_request(
            combined_data
        )

        # Handle missing or ambiguous conversion information.
        if validation["status"] == "clarification":

            pending_field = None

            # Resolve ambiguous currencies before requesting
            # other missing conversion parameters.
            for field in (
                "from_currency",
                "to_currency"
            ):
                value = combined_data.get(field)

                if value:
                    resolution = (
                        clarification.clarify_currency_name(
                            value
                        )
                    )

                    if resolution["status"] == "clarification":
                        pending_field = field
                        break

            # Identify the next required missing parameter.
            if pending_field is None:
                missing = _identify_missing_fields(
                    combined_data,
                    modules
                )

                if missing:
                    pending_field = missing[0]

            combined_data["pending_field"] = pending_field

            # Preserve partial information for the next turn.
            _update_state(
                session_id,
                combined_data,
                modules
            )

            return validation

        # Invalid requests must not proceed to conversion.
        if validation["status"] == "error":
            return validation

        # Retrieve validated conversion parameters.
        validated = validation["data"]

        amount = validated["amount"]

        from_currency = validated[
            "from_currency"
        ]

        to_currency = validated[
            "to_currency"
        ]

        rate_date = validated.get(
            "rate_date"
        )

        # Select the latest available sample date when the
        # user has not supplied a specific exchange rate date.
        if not rate_date:
            rate_date = _get_latest_rate_date()

        # Delegate conversion calculations to the engine.
        try:
            result = _perform_conversion(
                amount,
                from_currency,
                to_currency,
                rate_date,
                modules
            )

        except modules[
            "currency_engine"
        ].CurrencyConversionError as exc:

            logger.warning(
                "Currency conversion failed: %s",
                exc
            )

            # Expected conversion failures should return
            # meaningful messages instead of generic errors.
            return make_response(
                "error",
                str(exc),
                error="CONVERSION_ERROR"
            )

        # Update session context only after successful conversion.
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

        # Clear completed clarification state.
        state_module.clear_pending_field(
            session_id
        )

        # Store the successful conversion in session history.
        state_module.save_conversion(
            session_id,
            result
        )

        # Generate the final standardized conversion response.
        return generator.generate_conversion_response(
            result
        )

    except ValueError as exc:

        logger.warning(
            "Invalid conversion input: %s",
            exc
        )

        return make_response(
            "error",
            str(exc),
            error="INVALID_INPUT"
        )

    except Exception:

        # Log unexpected failures without exposing internal
        # stack traces through the user interface.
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
# Public application controller
# ---------------------------------------------------------

def process_user_message(
    message: str,
    session_id: str,
    application: Optional[dict] = None
) -> dict:
    """
    Process a user message received from the application interface.

    Recognizes conversational commands and greetings before
    routing conversion requests to the processing pipeline.

    Args:
        message: Natural-language message entered by the user.
        session_id: Unique conversation identifier.
        application: Optional initialized application object.

    Returns:
        Standardized application response dictionary.

    Notes:
        Greetings preserve existing conversion context.
        Reset requests clear backend conversation state.
        Other conversation turns are recorded in session history.
    """

    # Delegate invalid inputs to the standard validation
    # pipeline to maintain consistent error responses.
    if (
        not isinstance(message, str)
        or not message.strip()
        or not isinstance(session_id, str)
        or not session_id.strip()
    ):
        return _process_conversion_message(
            message,
            session_id,
            application
        )

    try:

        if application is None:
            application = initialize_application()

        modules = application["modules"]

        normalized_command = _normalize_command(
            message
        )

        # Process reset requests before recording conversation
        # history or extracting conversion parameters.
        if _is_reset_command(
            message,
            modules
        ):
            return reset_application_session(
                session_id,
                application
            )

        # Record the incoming conversation turn.
        _record_message(
            session_id,
            "user",
            message,
            modules
        )

        # Greetings must not trigger currency conversions
        # or modify previously stored conversion parameters.
        if normalized_command in GREETING_MESSAGES:

            response = make_response(
                "success",
                "Hello! How can I help you "
                "with currency conversion?"
            )

        else:

            response = _process_conversion_message(
                message,
                session_id,
                application
            )

        # Record the assistant response in session history.
        _record_message(
            session_id,
            "assistant",
            response["message"],
            modules
        )

        return response

    except Exception:

        logger.exception(
            "Unable to process conversation turn."
        )

        return make_response(
            "error",
            "Unable to process your message. "
            "Please try again.",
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
    Reset the conversation associated with a session.

    Clears stored conversion parameters, pending clarification
    information, and conversation history through the state
    management interface.

    Supports both application-level reset controls and
    recognized text-based reset commands.

    Args:
        session_id: Unique conversation identifier.
        application: Optional initialized application object.

    Returns:
        Standardized success or error response.
    """

    if (
        not isinstance(session_id, str)
        or not session_id.strip()
    ):
        return make_response(
            "error",
            "Invalid conversation session.",
            error="INVALID_SESSION"
        )

    try:

        if application is None:
            application = initialize_application()

        modules = application["modules"]

        conversation = modules.get(
            "conversation_manager"
        )

        state_module = modules.get(
            "state_manager"
        )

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
                "Conversation reset interface is unavailable."
            )

        # Clear all state associated with the active session.
        function(session_id)

        logger.info(
            "Conversation session reset successfully."
        )

        return make_response(
            "success",
            "Your conversation has been reset. "
            "You can start a new currency conversion."
        )

    except Exception:

        logger.exception(
            "Failed to reset conversation."
        )

        return make_response(
            "error",
            "Unable to reset the conversation.",
            error="RESET_ERROR"
        )

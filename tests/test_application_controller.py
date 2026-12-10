
"""
Application Controller Regression Tests
=======================================

Automated regression tests for the application orchestration layer.

The test suite verifies:
    - Greeting recognition.
    - Standard currency conversion.
    - Multi-turn context retention.
    - Conversion amount correction.
    - Unrecognized request handling.
    - Unavailable exchange rate handling.
    - Conversation history persistence.
    - Text-based conversation reset.
    - Clarification after conversation reset.
    - Conversation session isolation.
    - Invalid session handling.

Each test uses an independent session identifier to prevent
shared conversation state from affecting test results.

The tests use the local sample exchange rate dataset to ensure
deterministic and reproducible execution without external APIs.
"""

from uuid import uuid4

import pytest

from src.application_controller import (
    initialize_application,
    process_user_message,
    reset_application_session
)

from src.state_manager import (
    get_conversation_history
)


# ---------------------------------------------------------
# Test fixtures
# ---------------------------------------------------------

@pytest.fixture
def application():
    """
    Initialize the backend application for each test.

    Returns:
        Initialized application containing backend modules.
    """

    return initialize_application()


@pytest.fixture
def session_id(application):
    """
    Create an isolated conversation session.

    The session is reset after each test to prevent state
    accumulation and cross-test interference.

    Yields:
        Unique conversation session identifier.
    """

    identifier = str(uuid4())

    yield identifier

    reset_application_session(
        identifier,
        application
    )


# ---------------------------------------------------------
# Greeting handling
# ---------------------------------------------------------

def test_initial_greeting(application, session_id):
    """
    Verify that a greeting receives an appropriate response
    without triggering a currency conversion.
    """

    response = process_user_message(
        "Hello",
        session_id,
        application
    )

    assert response["status"] == "success"
    assert "hello" in response["message"].lower()
    assert response["data"] is None
    assert response["error"] is None


def test_greeting_preserves_conversion_context(
    application,
    session_id
):
    """
    Verify that greetings do not trigger stale conversions
    or remove previously stored conversion parameters.
    """

    initial_response = process_user_message(
        "Convert 100 USD to INR",
        session_id,
        application
    )

    assert initial_response["status"] == "success"

    greeting_response = process_user_message(
        "Hello",
        session_id,
        application
    )

    assert greeting_response["status"] == "success"
    assert greeting_response["data"] is None
    assert "hello" in greeting_response["message"].lower()

    followup_response = process_user_message(
        "What about 250?",
        session_id,
        application
    )

    assert followup_response["status"] == "success"

    assert float(
        followup_response["data"]["converted_amount"]
    ) == pytest.approx(21437.50)


# ---------------------------------------------------------
# Standard currency conversion
# ---------------------------------------------------------

def test_controller_standard_conversion(
    application,
    session_id
):
    """
    Verify the complete application-level conversion pipeline
    using the latest available sample exchange rate.
    """

    response = process_user_message(
        "Convert 100 USD to INR",
        session_id,
        application
    )

    assert response["status"] == "success"
    assert response["error"] is None

    data = response["data"]

    assert data["from_currency"] == "USD"
    assert data["to_currency"] == "INR"

    assert float(
        data["converted_amount"]
    ) == pytest.approx(8575.00)

    assert float(
        data["exchange_rate"]
    ) == pytest.approx(85.75)

    assert data["rate_date"] == "2026-12-02"


# ---------------------------------------------------------
# Multi-turn conversation handling
# ---------------------------------------------------------

def test_controller_followup_amount(
    application,
    session_id
):
    """
    Verify that a follow-up amount reuses the previously
    established source and target currencies.
    """

    initial_response = process_user_message(
        "Convert 100 USD to INR",
        session_id,
        application
    )

    assert initial_response["status"] == "success"

    response = process_user_message(
        "What about 250?",
        session_id,
        application
    )

    assert response["status"] == "success"

    data = response["data"]

    assert float(data["amount"]) == pytest.approx(250.00)
    assert data["from_currency"] == "USD"
    assert data["to_currency"] == "INR"

    assert float(
        data["converted_amount"]
    ) == pytest.approx(21437.50)


def test_controller_amount_correction(
    application,
    session_id
):
    """
    Verify that an explicit amount correction replaces the
    previous amount while preserving currency context.
    """

    initial_response = process_user_message(
        "Convert 100 USD to INR",
        session_id,
        application
    )

    assert initial_response["status"] == "success"

    response = process_user_message(
        "Actually make it 500",
        session_id,
        application
    )

    assert response["status"] == "success"

    data = response["data"]

    assert float(data["amount"]) == pytest.approx(500.00)
    assert data["from_currency"] == "USD"
    assert data["to_currency"] == "INR"

    assert float(
        data["converted_amount"]
    ) == pytest.approx(42875.00)


# ---------------------------------------------------------
# Unrecognized request handling
# ---------------------------------------------------------

def test_unknown_request_with_existing_context(
    application,
    session_id
):
    """
    Verify that an unrelated request does not trigger a
    conversion using previously stored parameters.
    """

    initial_response = process_user_message(
        "Convert 100 USD to INR",
        session_id,
        application
    )

    assert initial_response["status"] == "success"

    response = process_user_message(
        "Please tell me a joke",
        session_id,
        application
    )

    assert response["status"] == "error"
    assert response["error"] == "UNKNOWN_REQUEST"
    assert response["data"] is None

    assert (
        "currency conversion"
        in response["message"].lower()
    )


# ---------------------------------------------------------
# Exchange rate availability
# ---------------------------------------------------------

def test_unavailable_rate_date_error_message(
    application,
    session_id
):
    """
    Verify that an unavailable historical rate produces
    a specific conversion error rather than a generic
    application failure.
    """

    response = process_user_message(
        "Convert 100 USD to INR on 2025-01-01",
        session_id,
        application
    )

    assert response["status"] == "error"
    assert response["error"] == "CONVERSION_ERROR"
    assert response["data"] is None

    assert (
        "2025-01-01"
        in response["message"]
    )

    assert (
        "no exchange rates available"
        in response["message"].lower()
    )


# ---------------------------------------------------------
# Conversation history
# ---------------------------------------------------------

def test_controller_conversation_history(
    application,
    session_id
):
    """
    Verify that user and assistant messages are recorded
    across multiple conversation turns.
    """

    messages = [
        "Hello",
        "Convert 100 USD to INR",
        "What about 250?"
    ]

    for message in messages:
        response = process_user_message(
            message,
            session_id,
            application
        )

        assert response["status"] == "success"

    history = get_conversation_history(
        session_id
    )

    # Each conversation turn contains one user message
    # and one assistant response.
    assert len(history) == 6


# ---------------------------------------------------------
# Conversation reset
# ---------------------------------------------------------

def test_text_based_conversation_reset(
    application,
    session_id
):
    """
    Verify that a text-based reset clears previously stored
    conversion context and conversation history.
    """

    initial_response = process_user_message(
        "Convert 100 USD to INR",
        session_id,
        application
    )

    assert initial_response["status"] == "success"

    assert len(
        get_conversation_history(session_id)
    ) == 2

    reset_response = process_user_message(
        "Reset",
        session_id,
        application
    )

    assert reset_response["status"] == "success"
    assert reset_response["error"] is None

    assert (
        "reset"
        in reset_response["message"].lower()
    )

    assert len(
        get_conversation_history(session_id)
    ) == 0

    response = process_user_message(
        "Convert 100 USD",
        session_id,
        application
    )

    # The target currency must be requested again because
    # the previous conversation context has been cleared.
    assert response["status"] == "clarification"


def test_clarification_completion_after_reset(
    application,
    session_id
):
    """
    Verify that a new conversion can be completed through
    clarification after resetting an existing conversation.
    """

    initial_response = process_user_message(
        "Convert 500 EUR to GBP",
        session_id,
        application
    )

    assert initial_response["status"] == "success"

    reset_response = process_user_message(
        "Reset",
        session_id,
        application
    )

    assert reset_response["status"] == "success"

    clarification_response = process_user_message(
        "Convert 100 USD",
        session_id,
        application
    )

    assert (
        clarification_response["status"]
        == "clarification"
    )

    final_response = process_user_message(
        "INR",
        session_id,
        application
    )

    assert final_response["status"] == "success"

    data = final_response["data"]

    assert data["from_currency"] == "USD"
    assert data["to_currency"] == "INR"

    assert float(
        data["converted_amount"]
    ) == pytest.approx(8575.00)


# ---------------------------------------------------------
# Conversation session isolation
# ---------------------------------------------------------

def test_controller_session_isolation(
    application,
    session_id
):
    """
    Verify that conversation context is isolated between
    independently identified application sessions.
    """

    second_session_id = str(uuid4())

    try:
        first_response = process_user_message(
            "Convert 100 USD to INR",
            session_id,
            application
        )

        assert first_response["status"] == "success"

        second_response = process_user_message(
            "Convert 100 USD",
            second_session_id,
            application
        )

        assert (
            second_response["status"]
            == "clarification"
        )

    finally:
        reset_application_session(
            second_session_id,
            application
        )


# ---------------------------------------------------------
# Invalid session handling
# ---------------------------------------------------------

def test_invalid_session_identifier(application):
    """
    Verify that an invalid session identifier is rejected
    before conversation processing begins.
    """

    response = process_user_message(
        "Convert 100 USD to INR",
        "",
        application
    )

    assert response["status"] == "error"
    assert response["error"] == "INVALID_SESSION"
    assert response["data"] is None


def test_invalid_reset_session_identifier(application):
    """
    Verify that a reset request with an invalid session
    identifier returns a standardized validation error.
    """

    response = reset_application_session(
        "",
        application
    )

    assert response["status"] == "error"
    assert response["error"] == "INVALID_SESSION"
    assert response["data"] is None

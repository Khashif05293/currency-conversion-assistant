
import pytest
from uuid import uuid4

from src.application_controller import (
    initialize_application,
    process_user_message
)

from src.response_generator import (
    validate_response_contract
)


# =====================================================
# Test fixtures and helper functions
# =====================================================

@pytest.fixture
def application():
    return initialize_application()


@pytest.fixture
def session_id():
    return str(uuid4())


def send_message(application, session_id, message):
    response = process_user_message(
        message,
        session_id,
        application
    )

    assert validate_response_contract(response)

    return response


# =====================================================
# 1. Standard currency conversion
# =====================================================

def test_standard_conversion(application, session_id):
    response = send_message(
        application,
        session_id,
        "Convert 100 USD to INR"
    )

    assert response["status"] == "success"
    assert response["data"]["amount"] == 100
    assert response["data"]["from_currency"] == "USD"
    assert response["data"]["to_currency"] == "INR"

    assert response["data"]["converted_amount"] == (
        pytest.approx(8575.0)
    )

    assert response["data"]["rate_date"] == "2026-12-02"
    assert response["error"] is None


# =====================================================
# 2. Missing currency and follow-up
# =====================================================

def test_missing_target_currency(application, session_id):
    response = send_message(
        application,
        session_id,
        "Convert 100 USD"
    )

    assert response["status"] == "clarification"
    assert response["data"] is None
    assert response["error"] is None

    followup = send_message(
        application,
        session_id,
        "INR"
    )

    assert followup["status"] == "success"
    assert followup["data"]["amount"] == 100
    assert followup["data"]["from_currency"] == "USD"
    assert followup["data"]["to_currency"] == "INR"

    assert followup["data"]["converted_amount"] == (
        pytest.approx(8575.0)
    )


# =====================================================
# 3. Ambiguous currency clarification
# =====================================================

def test_ambiguous_currency(application, session_id):
    response = send_message(
        application,
        session_id,
        "Convert 100 dollars to INR"
    )

    assert response["status"] == "clarification"
    assert response["data"] is None
    assert response["error"] is None

    for currency in ["USD", "AUD", "CAD", "SGD"]:
        assert currency in response["message"]

    followup = send_message(
        application,
        session_id,
        "AUD"
    )

    assert followup["status"] == "success"
    assert followup["data"]["from_currency"] == "AUD"
    assert followup["data"]["to_currency"] == "INR"

    assert followup["data"]["converted_amount"] == (
        pytest.approx(5604.58)
    )


# =====================================================
# 4. Unsupported currency
# =====================================================

def test_unsupported_currency(application, session_id):
    response = send_message(
        application,
        session_id,
        "Convert 100 XYZ to INR"
    )

    assert response["status"] == "error"
    assert response["error"] == "UNSUPPORTED_CURRENCY"
    assert response["data"] is None


# =====================================================
# 5. Negative and zero amounts
# =====================================================

@pytest.mark.parametrize("amount", [-100, 0])
def test_non_positive_amount(
    application,
    session_id,
    amount
):
    response = send_message(
        application,
        session_id,
        f"Convert {amount} USD to INR"
    )

    assert response["status"] == "error"
    assert response["error"] == "INVALID_AMOUNT"
    assert response["data"] is None


# =====================================================
# 6. Cross-currency conversion
# =====================================================

def test_cross_currency_conversion(
    application,
    session_id
):
    response = send_message(
        application,
        session_id,
        "Convert 100 AUD to INR"
    )

    assert response["status"] == "success"

    assert response["data"]["converted_amount"] == (
        pytest.approx(5604.58)
    )


# =====================================================
# 7. Same-currency conversion
# =====================================================

def test_same_currency_conversion(
    application,
    session_id
):
    response = send_message(
        application,
        session_id,
        "Convert 100 USD to USD"
    )

    assert response["status"] == "success"
    assert response["data"]["converted_amount"] == 100
    assert response["data"]["exchange_rate"] == 1


# =====================================================
# 8. Explicit exchange-rate date
# =====================================================

def test_explicit_rate_date(application, session_id):
    response = send_message(
        application,
        session_id,
        "Convert 100 USD to INR on 2026-12-01"
    )

    assert response["status"] == "success"
    assert response["data"]["rate_date"] == "2026-12-01"

    assert response["data"]["converted_amount"] == (
        pytest.approx(8550.0)
    )


# =====================================================
# 9. Unavailable exchange-rate date
# =====================================================

def test_unavailable_rate_date(application, session_id):
    response = send_message(
        application,
        session_id,
        "Convert 100 USD to INR on 2025-01-01"
    )

    assert response["status"] == "error"
    assert response["data"] is None
    assert response["error"] is not None


# =====================================================
# 10. Context retention
# =====================================================

def test_context_retention(application, session_id):
    first = send_message(
        application,
        session_id,
        "Convert 100 USD to INR"
    )

    assert first["status"] == "success"

    followup = send_message(
        application,
        session_id,
        "What about 200?"
    )

    assert followup["status"] == "success"
    assert followup["data"]["amount"] == 200
    assert followup["data"]["from_currency"] == "USD"
    assert followup["data"]["to_currency"] == "INR"

    assert followup["data"]["converted_amount"] == (
        pytest.approx(17150.0)
    )


# =====================================================
# 11. Session isolation
# =====================================================

def test_session_isolation(application):
    session_a = str(uuid4())
    session_b = str(uuid4())

    first = send_message(
        application,
        session_a,
        "Convert 100 USD to INR"
    )

    assert first["status"] == "success"

    second = send_message(
        application,
        session_b,
        "Convert 200 EUR"
    )

    assert second["status"] == "clarification"
    assert second["data"] is None


# =====================================================
# 12. UAE Dirham conversion
# =====================================================

def test_aed_conversion(application, session_id):
    response = send_message(
        application,
        session_id,
        "Convert 100 USD to AED"
    )

    assert response["status"] == "success"
    assert response["data"]["to_currency"] == "AED"

    assert response["data"]["converted_amount"] == (
        pytest.approx(367.0)
    )


# =====================================================
# 13. Empty input handling
# =====================================================

def test_empty_input(application, session_id):
    response = send_message(
        application,
        session_id,
        ""
    )

    assert response["status"] in {
        "error", "clarification"
    }

    assert response["data"] is None


# =====================================================
# 14. JSON contract across response types
# =====================================================

@pytest.mark.parametrize("message, expected_status", [
    ("Convert 100 USD to INR", "success"),
    ("Convert 100 USD", "clarification"),
    ("Convert -100 USD to INR", "error")
])
def test_json_contract_across_responses(
    application,
    session_id,
    message,
    expected_status
):
    response = send_message(
        application,
        session_id,
        message
    )

    assert response["status"] == expected_status

    assert set(response.keys()) == {
        "status",
        "message",
        "data",
        "error"
    }

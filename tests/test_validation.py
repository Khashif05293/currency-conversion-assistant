
import json
import pytest

from src.validators import (
    validate_amount,
    normalize_amount,
    validate_currency_code,
    get_supported_currencies
)

from src.clarification import (
    identify_missing_fields,
    clarify_currency_name,
    generate_clarification
)

from src.response_generator import (
    validate_conversion_request,
    validate_response_contract,
    generate_error_response,
    generate_conversion_response,
    serialize_response
)


# =====================================================
# 1. Amount validation
# =====================================================

@pytest.mark.parametrize("amount", [
    100,
    100.50,
    "100",
    "1,000.50",
    0.01
])
def test_valid_amount(amount):
    assert validate_amount(amount) is True


@pytest.mark.parametrize("amount", [
    -100,
    0,
    "abc",
    "",
    None,
    True,
    float("inf"),
    float("nan"),
    "1,00"
])
def test_invalid_amount(amount):
    assert validate_amount(amount) is False


def test_amount_normalization():
    assert normalize_amount("1,000.50") == 1000.50


# =====================================================
# 2. Currency validation
# =====================================================

def test_supported_currency_dataset():
    expected = {
        "USD", "INR", "EUR", "GBP", "JPY",
        "AUD", "CAD", "SGD", "AED"
    }

    assert get_supported_currencies() == expected


@pytest.mark.parametrize("currency", [
    "USD",
    "INR",
    "AED",
    "usd",
    " eur "
])
def test_supported_currency(currency):
    assert validate_currency_code(currency) is True


@pytest.mark.parametrize("currency", [
    "XYZ",
    "CHF",
    "CNY",
    "",
    None
])
def test_unsupported_currency(currency):
    assert validate_currency_code(currency) is False


# =====================================================
# 3. Currency name resolution
# =====================================================

@pytest.mark.parametrize("name, expected", [
    ("US dollars", "USD"),
    ("Indian rupees", "INR"),
    ("British pounds", "GBP"),
    ("Japanese yen", "JPY"),
    ("UAE Dirham", "AED")
])
def test_currency_name_resolution(name, expected):
    response = clarify_currency_name(name)

    assert response["status"] == "success"
    assert response["data"]["currency_code"] == expected
    assert response["error"] is None
    assert validate_response_contract(response)


def test_ambiguous_currency():
    response = clarify_currency_name("dollars")

    assert response["status"] == "clarification"
    assert response["data"] is None
    assert response["error"] is None

    for currency in ["USD", "AUD", "CAD", "SGD"]:
        assert currency in response["message"]

    assert validate_response_contract(response)


def test_unknown_currency_name():
    response = clarify_currency_name("XYZ")

    assert response["status"] == "error"
    assert response["error"] == "UNSUPPORTED_CURRENCY"
    assert response["data"] is None


# =====================================================
# 4. Missing information and clarification
# =====================================================

def test_missing_fields():
    data = {
        "amount": 100,
        "from_currency": "USD"
    }

    assert identify_missing_fields(data) == ["to_currency"]


def test_complete_fields():
    data = {
        "amount": 100,
        "from_currency": "USD",
        "to_currency": "INR"
    }

    assert identify_missing_fields(data) == []


def test_empty_request_fields():
    assert identify_missing_fields({}) == [
        "amount",
        "from_currency",
        "to_currency"
    ]


def test_clarification_response():
    response = generate_clarification(["to_currency"])

    assert response["status"] == "clarification"
    assert response["data"] is None
    assert response["error"] is None
    assert validate_response_contract(response)


# =====================================================
# 5. Complete conversion request validation
# =====================================================

def test_valid_conversion_request():
    data = {
        "amount": "1,000.50",
        "from_currency": "US dollars",
        "to_currency": "inr",
        "rate_date": "2026-12-01"
    }

    response = validate_conversion_request(data)

    assert response["status"] == "success"

    assert response["data"] == {
        "amount": 1000.50,
        "from_currency": "USD",
        "to_currency": "INR",
        "rate_date": "2026-12-01"
    }

    assert response["error"] is None
    assert validate_response_contract(response)


def test_negative_amount_request():
    response = validate_conversion_request({
        "amount": -100,
        "from_currency": "USD",
        "to_currency": "INR"
    })

    assert response["status"] == "error"
    assert response["error"] == "INVALID_AMOUNT"
    assert response["data"] is None


def test_missing_currency_request():
    response = validate_conversion_request({
        "amount": 100,
        "from_currency": "USD"
    })

    assert response["status"] == "clarification"
    assert response["data"] is None


def test_invalid_request_type():
    response = validate_conversion_request(None)

    assert response["status"] == "error"
    assert response["error"] == "INVALID_INPUT"


# =====================================================
# 6. JSON response contract
# =====================================================

def test_error_response_contract():
    response = generate_error_response("INVALID_AMOUNT")

    assert set(response.keys()) == {
        "status", "message", "data", "error"
    }

    assert response["status"] == "error"
    assert response["data"] is None
    assert response["error"] == "INVALID_AMOUNT"
    assert validate_response_contract(response)


def test_invalid_response_contract():
    response = {
        "status": "success",
        "message": "Invalid structure"
    }

    assert validate_response_contract(response) is False


def test_json_serialization():
    response = generate_error_response("INVALID_AMOUNT")

    serialized = serialize_response(response)

    assert isinstance(serialized, str)
    assert json.loads(serialized) == response


# =====================================================
# 7. Final conversion response generation
# =====================================================

def test_conversion_response_generation():
    result = {
        "amount": 100.0,
        "from_currency": "USD",
        "to_currency": "INR",
        "exchange_rate": 85.5,
        "converted_amount": 8550.0,
        "rate_date": "2026-12-01"
    }

    response = generate_conversion_response(result)

    assert response["status"] == "success"
    assert response["data"] == result
    assert response["error"] is None

    assert "8550.0 INR" in response["message"]
    assert "85.5" in response["message"]
    assert "2026-12-01" in response["message"]

    assert validate_response_contract(response)

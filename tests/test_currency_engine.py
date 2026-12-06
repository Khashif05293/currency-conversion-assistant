
import pytest

from src.currency_engine import (
    CurrencyEngine,
    CurrencyConversionError
)


@pytest.fixture
def engine():
    return CurrencyEngine()


# Test 1: USD to INR conversion
def test_usd_to_inr(engine):

    result = engine.convert_currency(
        100, "USD", "INR", "2026-12-01"
    )

    assert result["converted_amount"] == 8550.00


# Test 2: INR to USD conversion
def test_inr_to_usd(engine):

    result = engine.convert_currency(
        8550, "INR", "USD", "2026-12-01"
    )

    assert result["converted_amount"] == 100.00


# Test 3: Cross-currency conversion
def test_eur_to_inr(engine):

    result = engine.convert_currency(
        100, "EUR", "INR", "2026-12-01"
    )

    assert result["converted_amount"] == 9941.86


# Test 4: Same currency conversion
def test_same_currency(engine):

    result = engine.convert_currency(
        500, "USD", "USD", "2026-12-01"
    )

    assert result["converted_amount"] == 500.00
    assert result["exchange_rate"] == 1.00


# Test 5: Different date conversion
def test_different_date(engine):

    result = engine.convert_currency(
        100, "USD", "INR", "2026-12-02"
    )

    assert result["converted_amount"] == 8575.00


# Test 6: Negative amount
def test_negative_amount(engine):

    with pytest.raises(CurrencyConversionError):

        engine.convert_currency(
            -100, "USD", "INR", "2026-12-01"
        )


# Test 7: Unsupported currency
def test_unsupported_currency(engine):

    with pytest.raises(CurrencyConversionError):

        engine.convert_currency(
            100, "XYZ", "INR", "2026-12-01"
        )


# Test 8: Unavailable exchange rate date
def test_unavailable_date(engine):

    with pytest.raises(CurrencyConversionError):

        engine.convert_currency(
            100, "USD", "INR", "2020-01-01"
        )


# Test 9: Invalid amount
def test_invalid_amount(engine):

    with pytest.raises(CurrencyConversionError):

        engine.convert_currency(
            "abc", "USD", "INR", "2026-12-01"
        )


# Test 10: Invalid date format
def test_invalid_date(engine):

    with pytest.raises(CurrencyConversionError):

        engine.convert_currency(
            100, "USD", "INR", "01-12-2026"
        )


# Test 11: Zero amount
def test_zero_amount(engine):

    with pytest.raises(CurrencyConversionError):

        engine.convert_currency(
            0, "USD", "INR", "2026-12-01"
        )


# Test 12: Lowercase currency codes
def test_lowercase_currency(engine):

    result = engine.convert_currency(
        100, "usd", "inr", "2026-12-01"
    )

    assert result["converted_amount"] == 8550.00

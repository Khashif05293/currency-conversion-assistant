
"""
Currency Conversion Engine
==========================

Business logic component responsible for performing currency
conversions using dated sample exchange rates.

The engine validates conversion parameters, retrieves exchange
rates through the repository interface, performs calculations
using Decimal arithmetic, and returns structured conversion
results.

Design principles:
    - Separation of business logic and data access.
    - Decimal arithmetic for financial calculation precision.
    - Consistent rounding using ROUND_HALF_UP.
    - Dependency injection for independent unit testing.
    - Deterministic results using dated sample exchange rates.
    - Consistent exception handling across application components.
"""

from datetime import date as Date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from src.rate_repository import RateRepository, RateNotFoundError


class CurrencyConversionError(Exception):
    """
    Exception raised when a currency conversion cannot be completed.

    Covers invalid conversion parameters, unavailable exchange
    rates, and calculation failures.

    Provides a consistent error interface for downstream
    application components.
    """

    pass


class CurrencyEngine:
    """
    Perform currency conversions using repository-provided rates.

    The engine is independent of the user interface and conversation
    management components, allowing the conversion logic to be
    tested and maintained independently.
    """

    def __init__(self, repository=None):
        """
        Initialize the currency conversion engine.

        Args:
            repository (RateRepository, optional):
                Repository used to retrieve exchange rates.
                A default repository is created when no
                repository is supplied.

        Dependency injection allows alternative repository
        implementations to be supplied during testing.
        """

        self.repository = (
            repository
            if repository is not None
            else RateRepository()
        )

    def convert_currency(
        self,
        amount,
        from_currency,
        to_currency,
        date
    ):
        """
        Convert an amount between two currencies using the
        exchange rate available for the specified date.

        Args:
            amount (int, float, str, or Decimal):
                Positive and finite amount to convert.

            from_currency (str):
                Three-letter source currency code.

            to_currency (str):
                Three-letter target currency code.

            date (str):
                Exchange rate date in YYYY-MM-DD format.

        Returns:
            dict: Structured conversion result containing:
                - amount: Original conversion amount.
                - from_currency: Source currency code.
                - to_currency: Target currency code.
                - exchange_rate: Applied exchange rate.
                - converted_amount: Calculated conversion amount.
                - rate_date: Date of the applied exchange rate.

        Raises:
            CurrencyConversionError:
                If conversion parameters are invalid, the
                requested exchange rate is unavailable, or
                the calculation cannot be completed.

        Example:
            An amount of 100 USD converted using an exchange
            rate of 85.75 INR per USD produces 8575.00 INR.

        Note:
            Exchange rates are obtained from a local sample
            dataset and do not represent live market rates.
        """

        # Validate and normalize the conversion amount.
        # String-based Decimal construction avoids unnecessary
        # binary floating-point precision artifacts.
        try:
            amount = Decimal(str(amount))

        except (InvalidOperation, ValueError):
            raise CurrencyConversionError(
                "Amount must be a valid number."
            )

        # Reject zero, negative, and non-finite amounts.
        if not amount.is_finite() or amount <= 0:
            raise CurrencyConversionError(
                "Amount must be greater than zero."
            )

        # Normalize currency codes for consistent rate lookup.
        from_currency = str(from_currency).strip().upper()
        to_currency = str(to_currency).strip().upper()

        # Validate the format of both currency codes.
        # Supported currency availability is checked separately
        # by the exchange rate repository.
        for currency in (from_currency, to_currency):

            if (
                len(currency) != 3
                or not currency.isascii()
                or not currency.isalpha()
            ):
                raise CurrencyConversionError(
                    f"Invalid currency code: {currency}"
                )

        # Validate the calendar date and enforce YYYY-MM-DD format.
        try:
            parsed_date = Date.fromisoformat(date)

            if parsed_date.isoformat() != date:
                raise ValueError

        except (ValueError, TypeError):
            raise CurrencyConversionError(
                "Date must be in YYYY-MM-DD format."
            )

        # Retrieve the applicable exchange rate through the
        # repository interface.
        try:
            exchange_rate = self.repository.get_rate(
                from_currency,
                to_currency,
                date
            )

        except (
            RateNotFoundError,
            ValueError,
            InvalidOperation,
            KeyError,
            OSError
        ) as error:

            # Translate repository failures into a consistent
            # conversion exception while preserving the cause.
            raise CurrencyConversionError(
                str(error)
            ) from error

        # Calculate the converted amount using Decimal arithmetic.
        #
        # Converted Amount = Original Amount × Exchange Rate
        #
        # ROUND_HALF_UP provides consistent two-decimal-place
        # rounding for the supported conversion results.
        try:
            converted_amount = (
                amount * exchange_rate
            ).quantize(
                Decimal("0.01"),
                rounding=ROUND_HALF_UP
            )

        except InvalidOperation as error:
            raise CurrencyConversionError(
                "Amount is too large to process."
            ) from error

        # Convert Decimal values to floats at the output boundary
        # for compatibility with JSON serialization, response
        # generation, and the application interface.
        #
        # Include the applied rate date for transparency and
        # reproducibility.
        return {
            "amount": float(amount),
            "from_currency": from_currency,
            "to_currency": to_currency,
            "exchange_rate": float(exchange_rate),
            "converted_amount": float(converted_amount),
            "rate_date": date
        }


def convert_currency(
    amount,
    from_currency,
    to_currency,
    date
):
    """
    Provide a public functional interface for currency conversion.

    Creates a CurrencyEngine instance using the default exchange
    rate repository and delegates conversion processing to it.

    Args:
        amount (int, float, str, or Decimal):
            Positive and finite amount to convert.

        from_currency (str):
            Three-letter source currency code.

        to_currency (str):
            Three-letter target currency code.

        date (str):
            Exchange rate date in YYYY-MM-DD format.

    Returns:
        dict: Structured currency conversion result.

    Raises:
        CurrencyConversionError:
            If validation, rate retrieval, or calculation fails.
    """

    engine = CurrencyEngine()

    return engine.convert_currency(
        amount,
        from_currency,
        to_currency,
        date
    )

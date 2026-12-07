
from decimal import (
    Decimal,
    InvalidOperation,
    ROUND_HALF_UP
)

from datetime import date as Date

from src.rate_repository import (
    RateRepository,
    RateNotFoundError
)


class CurrencyConversionError(Exception):
    """Raised when currency conversion fails."""
    pass


class CurrencyEngine:
    """Performs currency conversion."""

    def __init__(self, repository=None):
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

        # Step 1: Validate amount
        try:
            amount = Decimal(str(amount))

        except (InvalidOperation, ValueError):
            raise CurrencyConversionError(
                "Amount must be a valid number."
            )

        if not amount.is_finite() or amount <= 0:
            raise CurrencyConversionError(
                "Amount must be greater than zero."
            )

        # Step 2: Normalize currency codes
        from_currency = str(
            from_currency
        ).strip().upper()

        to_currency = str(
            to_currency
        ).strip().upper()

        # Step 3: Validate currency codes
        for currency in (
            from_currency,
            to_currency
        ):

            if (
                len(currency) != 3
                or not currency.isascii()
                or not currency.isalpha()
            ):
                raise CurrencyConversionError(
                    f"Invalid currency code: {currency}"
                )

        # Step 4: Validate date
        try:
            parsed_date = Date.fromisoformat(date)

            if parsed_date.isoformat() != date:
                raise ValueError

        except (ValueError, TypeError):
            raise CurrencyConversionError(
                "Date must be in YYYY-MM-DD format."
            )

        # Step 5: Retrieve exchange rate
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

            raise CurrencyConversionError(
                str(error)
            ) from error

        # Step 6: Perform currency conversion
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

        # Step 7: Return conversion result
        return {
            "amount": float(amount),
            "from_currency": from_currency,
            "to_currency": to_currency,
            "exchange_rate": float(exchange_rate),
            "converted_amount": float(converted_amount),
            "rate_date": date
        }


# Function for integration with other modules
def convert_currency(
    amount,
    from_currency,
    to_currency,
    date
):

    engine = CurrencyEngine()

    return engine.convert_currency(
        amount,
        from_currency,
        to_currency,
        date
    )

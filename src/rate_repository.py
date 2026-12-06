
import csv
from decimal import Decimal
from pathlib import Path


class RateNotFoundError(Exception):
    """Raised when an exchange rate is unavailable."""
    pass


class RateRepository:
    """Manages dated sample exchange rates."""

    def __init__(self, file_path=None):
        if file_path is None:
            file_path = (
                Path(__file__).resolve().parent.parent
                / "data"
                / "exchange_rates.csv"
            )

        self.file_path = Path(file_path)

    def load_rates(self, date):
        rates = {}

        if not self.file_path.exists():
            raise RateNotFoundError(
                "Exchange rate dataset not found."
            )

        with open(
            self.file_path,
            mode="r",
            encoding="utf-8",
            newline=""
        ) as file:

            reader = csv.DictReader(file)

            for row in reader:

                if row["date"] == date:

                    if row["base_currency"] != "USD":
                        raise ValueError(
                            "Base currency must be USD."
                        )

                    currency = row["currency"]
                    rate = Decimal(row["rate"])

                    if not rate.is_finite() or rate <= 0:
                        raise ValueError(
                            "Exchange rate must be positive."
                        )

                    if currency in rates:
                        raise ValueError(
                            f"Duplicate rate for {currency}."
                        )

                    rates[currency] = rate

        if not rates:
            raise RateNotFoundError(
                f"No exchange rates available for {date}."
            )

        if rates.get("USD") != Decimal("1"):
            raise ValueError(
                "USD base rate must be 1."
            )

        return rates

    def get_rate(
        self,
        from_currency,
        to_currency,
        date
    ):
        rates = self.load_rates(date)

        if from_currency not in rates:
            raise RateNotFoundError(
                f"Unsupported source currency: {from_currency}"
            )

        if to_currency not in rates:
            raise RateNotFoundError(
                f"Unsupported target currency: {to_currency}"
            )

        exchange_rate = (
            rates[to_currency]
            / rates[from_currency]
        )

        return exchange_rate

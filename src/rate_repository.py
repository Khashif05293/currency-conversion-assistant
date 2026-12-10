
"""
Exchange Rate Repository
========================

Data access component responsible for loading, validating, and
retrieving dated sample exchange rates from a local CSV dataset.

All exchange rates are stored relative to USD as the common
base currency. Cross-currency exchange rates are calculated
using the corresponding source and target currency rates.

Responsibilities:
    - Locate and access the exchange rate dataset.
    - Retrieve exchange rates for a specified date.
    - Validate exchange rate values and base currency consistency.
    - Detect duplicate currency entries.
    - Identify unsupported currencies and unavailable dates.
    - Calculate cross-currency exchange rates.

Design principles:
    - Separation of data access and business logic.
    - Decimal arithmetic for exchange rate precision.
    - Configurable dataset location for independent testing.
    - Deterministic results using dated sample exchange rates.
    - Consistent exception handling for unavailable rates.

The repository uses local sample data and does not depend on
external exchange rate APIs or internet connectivity.
"""

import csv
from decimal import Decimal
from pathlib import Path


class RateNotFoundError(Exception):
    """
    Exception raised when requested exchange rate data
    is unavailable.

    Covers missing datasets, unavailable exchange rate dates,
    and unsupported source or target currencies.

    Downstream application components can catch this exception
    and provide an appropriate user-facing response.
    """

    pass


class RateRepository:
    """
    Manage dated sample exchange rates stored in a CSV dataset.

    The repository retrieves and validates exchange rate records
    for a requested date and calculates exchange rates between
    supported currencies.

    Expected dataset columns:
        date:
            Exchange rate date in YYYY-MM-DD format.

        base_currency:
            Common base currency, which must be USD.

        currency:
            Three-letter currency code.

        rate:
            Number of currency units equivalent to one USD.

    All exchange rate values are represented using Decimal
    objects to maintain calculation precision.
    """

    def __init__(self, file_path=None):
        """
        Initialize the exchange rate repository.

        Args:
            file_path (str or Path, optional):
                Path to the exchange rate CSV dataset.

                If no path is provided, the default dataset
                located at data/exchange_rates.csv is used.

        The default path is resolved relative to the project
        directory rather than the current working directory.

        A configurable dataset path allows alternative datasets
        to be supplied during testing.
        """

        # Resolve the default dataset location independently
        # of the directory from which the application is launched.
        if file_path is None:
            file_path = (
                Path(__file__).resolve().parent.parent
                / "data"
                / "exchange_rates.csv"
            )

        self.file_path = Path(file_path)

    def load_rates(self, date):
        """
        Load and validate exchange rates for a specified date.

        Only records matching the requested date are included
        in the returned exchange rate mapping.

        Args:
            date (str):
                Requested exchange rate date in YYYY-MM-DD format.

        Returns:
            dict[str, Decimal]:
                Mapping of currency codes to their exchange rates
                relative to USD.

        Raises:
            RateNotFoundError:
                If the dataset does not exist or no exchange
                rates are available for the requested date.

            ValueError:
                If the base currency is not USD, an exchange
                rate is non-positive or non-finite, duplicate
                currency records exist, or the USD base rate
                is not equal to one.

            decimal.InvalidOperation:
                If an exchange rate cannot be converted into
                a valid Decimal value.

            KeyError:
                If a required CSV column is missing.

            OSError:
                If the dataset cannot be opened or read.

        Example:
            A sample exchange rate mapping may contain:

                {
                    "USD": Decimal("1"),
                    "INR": Decimal("85.75"),
                    "EUR": Decimal("0.87")
                }

            Each value represents the number of corresponding
            currency units equivalent to one USD.
        """

        rates = {}

        # Verify that the exchange rate dataset exists before
        # attempting to read its contents.
        if not self.file_path.exists():
            raise RateNotFoundError(
                "Exchange rate dataset not found."
            )

        # Read CSV records using column names rather than
        # positional indexes for clearer data access.
        with open(
            self.file_path,
            mode="r",
            encoding="utf-8",
            newline=""
        ) as file:

            reader = csv.DictReader(file)

            for row in reader:

                # Select only records associated with the
                # requested exchange rate date.
                if row["date"] == date:

                    # All rates must use USD as the common
                    # base currency for cross-rate calculations.
                    if row["base_currency"] != "USD":
                        raise ValueError(
                            "Base currency must be USD."
                        )

                    currency = row["currency"]

                    # Construct Decimal directly from the CSV
                    # string to avoid binary floating-point
                    # precision artifacts.
                    rate = Decimal(row["rate"])

                    # Reject zero, negative, NaN, and infinite
                    # exchange rate values.
                    if not rate.is_finite() or rate <= 0:
                        raise ValueError(
                            "Exchange rate must be positive."
                        )

                    # Prevent duplicate currency entries from
                    # silently overwriting previously loaded rates.
                    if currency in rates:
                        raise ValueError(
                            f"Duplicate rate for {currency}."
                        )

                    rates[currency] = rate

        # Do not substitute another date when the requested
        # historical exchange rates are unavailable.
        if not rates:
            raise RateNotFoundError(
                f"No exchange rates available for {date}."
            )

        # The USD reference rate must equal one to ensure
        # consistency across all cross-currency calculations.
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
        """
        Retrieve the exchange rate between two currencies
        for a specified date.

        Exchange rates are calculated using USD as the common
        reference currency.

        Args:
            from_currency (str):
                Normalized three-letter source currency code.

            to_currency (str):
                Normalized three-letter target currency code.

            date (str):
                Requested exchange rate date in YYYY-MM-DD format.

        Returns:
            Decimal:
                Number of target currency units equivalent to
                one unit of the source currency.

        Raises:
            RateNotFoundError:
                If the requested date, source currency, or
                target currency is unavailable.

            ValueError:
                If the underlying exchange rate dataset
                contains inconsistent or invalid records.

        Calculation:
            Cross Rate = Target Currency Rate / Source Currency Rate

        Example:
            Given the following USD-based sample rates:

                1 USD = 85.75 INR
                1 USD = 0.87 EUR

            The EUR-to-INR exchange rate is calculated as:

                EUR to INR = 85.75 / 0.87
                           = approximately 98.56321839

            The conversion engine subsequently multiplies this
            rate by the original conversion amount and applies
            the required monetary rounding.

        Note:
            Currency normalization and conversion amount
            validation are handled by the currency engine.
            Dataset validation errors are propagated to the
            calling component.
        """

        # Retrieve the validated exchange rates for the
        # requested date.
        rates = self.load_rates(date)

        # Ensure that the source currency is supported.
        if from_currency not in rates:
            raise RateNotFoundError(
                f"Unsupported source currency: {from_currency}"
            )

        # Ensure that the target currency is supported.
        if to_currency not in rates:
            raise RateNotFoundError(
                f"Unsupported target currency: {to_currency}"
            )

        # Calculate the cross-currency exchange rate using
        # USD as the common reference currency.
        #
        # When both currencies are identical, the calculation
        # naturally produces an exchange rate of one.
        exchange_rate = (
            rates[to_currency]
            / rates[from_currency]
        )

        # Preserve Decimal precision for downstream financial
        # calculations. Monetary rounding is performed by
        # the currency conversion engine.
        return exchange_rate

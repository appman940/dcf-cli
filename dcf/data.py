
"""Load and process financial assumptions from JSON files."""

import json
import math
from pathlib import Path

from dcf.cost_of_capital import (
    calculate_cost_of_equity,
    calculate_wacc,
)
from dcf.projections import (
    FinancialProjection,
    project_financials,
)
from dcf.valuation import (
    ValuationResult,
    perform_valuation,
)

REQUIRED_FIELDS = {
    "financials": (
        "base_revenue",
        "debt",
        "cash",
        "shares_outstanding",
    ),
    "projections": (
        "revenue_growth_rates",
        "ebitda_margin",
        "depreciation_rate",
        "capex_rate",
        "nwc_rate",
        "tax_rate",
    ),
    "cost_of_capital": (
        "risk_free_rate",
        "beta",
        "equity_risk_premium",
        "pretax_cost_of_debt",
        "equity_market_value",
        "debt_market_value",
    ),
    "terminal_value": (
        "terminal_growth_rate",
        "exit_multiple",
    ),
}

def validate_numeric_field(
    name: str,
    value: object,
) -> None:
    """Ensure a field contains a finite numeric value."""

    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
    ):
        raise ValueError(
            f"{name} must be a finite number."
        )

def validate_company_data(data: dict) -> None:
    """Validate the structure and types of company data."""

    if not isinstance(data, dict):
        raise ValueError(
            "Company data must be a JSON object."
        )

    for field in (
        "company_name",
        "ticker",
        "currency",
        "units",
    ):
        value = data.get(field)

        if not isinstance(value, str) or not value.strip():
            raise ValueError(
                f"{field} must be a nonempty string."
            )

    if data["units"] not in (
        "units",
        "thousands",
        "millions",
        "billions",
    ):
        raise ValueError(
            "Units must be units, thousands, "
            "millions, or billions."
        )

    for section, fields in REQUIRED_FIELDS.items():

        if section not in data:
            raise ValueError(
                f"Missing required section: {section}"
            )

        if not isinstance(data[section], dict):
            raise ValueError(
                f"{section} must be a JSON object."
            )

        for field in fields:

            if field not in data[section]:
                raise ValueError(
                    f"Missing required field: "
                    f"{section}.{field}"
                )

            value = data[section][field]

            if field == "revenue_growth_rates":

                if not isinstance(value, list) or not value:
                    raise ValueError(
                        "Revenue growth rates must "
                        "be a nonempty list."
                    )

                for index, rate in enumerate(value):
                    validate_numeric_field(
                        f"Revenue growth year {index + 1}",
                        rate,
                    )

            else:
                validate_numeric_field(
                    f"{section}.{field}",
                    value,
                )

    financials = data["financials"]

    for field in (
        "base_nwc",
        "market_share_price",
    ):
        if financials.get(field) is not None:
            validate_numeric_field(
                f"financials.{field}",
                financials[field],
            )

def load_company_data(
    file_path: str | Path,
) -> dict:
    """Load financial assumptions from a JSON file."""

    path = Path(file_path)

    if not path.is_file():
        raise FileNotFoundError(
            f"Company file not found: {path}"
        )

    try:
        with path.open(
            "r",
            encoding="utf-8",
        ) as file:
            data = json.load(file)

    except json.JSONDecodeError as error:
        raise ValueError(
            f"Invalid JSON file: {path}"
        ) from error

    validate_company_data(data)

    return data

def build_projections(
    data: dict,
) -> list[FinancialProjection]:
    """Generate financial projections from company data."""

    financials = data["financials"]
    assumptions = data["projections"]

    return project_financials(
        base_revenue=financials["base_revenue"],
        revenue_growth_rates=assumptions[
            "revenue_growth_rates"
        ],
        ebitda_margin=assumptions["ebitda_margin"],
        depreciation_rate=assumptions[
            "depreciation_rate"
        ],
        capex_rate=assumptions["capex_rate"],
        nwc_rate=assumptions["nwc_rate"],
        tax_rate=assumptions["tax_rate"],
        base_nwc=financials.get("base_nwc"),
    )

def build_wacc(data: dict) -> float:
    """Calculate WACC from company assumptions."""

    capital = data["cost_of_capital"]

    cost_of_equity = calculate_cost_of_equity(
        risk_free_rate=capital["risk_free_rate"],
        beta=capital["beta"],
        equity_risk_premium=capital[
            "equity_risk_premium"
        ],
    )

    return calculate_wacc(
        equity_value=capital["equity_market_value"],
        debt_value=capital["debt_market_value"],
        cost_of_equity=cost_of_equity,
        pretax_cost_of_debt=capital[
            "pretax_cost_of_debt"
        ],
        tax_rate=data["projections"]["tax_rate"],
    )

def value_company(
    data: dict,
    method: str = "gordon",
    wacc_override: float | None = None,
    growth_override: float | None = None,
    multiple_override: float | None = None,
) -> ValuationResult:
    """Perform a complete valuation from company data."""

    validate_company_data(data)

    projections = build_projections(data)

    financials = data["financials"]
    terminal = data["terminal_value"]

    wacc = (
        build_wacc(data)
        if wacc_override is None
        else wacc_override
    )

    terminal_growth_rate = (
        terminal["terminal_growth_rate"]
        if growth_override is None
        else growth_override
    )

    exit_multiple = (
        terminal["exit_multiple"]
        if multiple_override is None
        else multiple_override
    )

    return perform_valuation(
        projections=projections,
        wacc=wacc,
        debt=financials["debt"],
        cash=financials["cash"],
        shares_outstanding=financials[
            "shares_outstanding"
        ],
        method=method,
        terminal_growth_rate=terminal_growth_rate,
        exit_multiple=exit_multiple,
        market_share_price=financials.get(
            "market_share_price"
        ),
    )
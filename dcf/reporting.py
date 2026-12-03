
"""Terminal reporting and CSV exports for DCF valuations."""

import csv
from pathlib import Path

from rich.console import Console
from rich.table import Table

from dcf.projections import FinancialProjection
from dcf.valuation import ValuationResult

def display_projections(
    projections: list[FinancialProjection],
    currency: str,
    units: str,
    console: Console,
) -> None:
    """Display projected financial statements."""

    table = Table(
        title=f"Financial Projections ({currency}, {units})",
        header_style="bold cyan",
        show_lines=True,
    )

    table.add_column("Financial Metric")

    for projection in projections:
        table.add_column(
            f"Year {projection.year}",
            justify="right",
        )

    metrics = [
        ("Revenue Growth", "revenue_growth"),
        ("Revenue", "revenue"),
        ("EBITDA", "ebitda"),
        ("Depreciation & Amortization", "depreciation"),
        ("EBIT", "ebit"),
        ("Taxes", "taxes"),
        ("NOPAT", "nopat"),
        ("Capital Expenditures", "capex"),
        ("Net Working Capital", "net_working_capital"),
        ("Change in NWC", "change_in_nwc"),
        ("Unlevered Free Cash Flow", "free_cash_flow"),
    ]

    for label, attribute in metrics:
        values = []

        for projection in projections:
            value = getattr(projection, attribute)

            if attribute == "revenue_growth":
                values.append(f"{value:.2%}")
            else:
                values.append(f"{value:,.2f}")

        style = (
            "bold green"
            if attribute == "free_cash_flow"
            else None
        )

        table.add_row(label, *values, style=style)

    console.print(table)

def display_valuation(
    data: dict,
    result: ValuationResult,
    console: Console,
) -> None:
    """Display a complete DCF valuation summary."""

    currency = data["currency"]
    units = data["units"]

    method_name = (
        "Gordon Growth"
        if result.method == "gordon"
        else "Exit Multiple"
    )

    table = Table(
        title="DCF Valuation Summary",
        header_style="bold cyan",
        show_lines=True,
    )

    table.add_column("Metric")
    table.add_column("Value", justify="right")

    table.add_row("Company", data["company_name"])
    table.add_row("Ticker", data["ticker"])
    table.add_row("Valuation Method", method_name)
    table.add_row("WACC", f"{result.wacc:.2%}")

    table.add_row(
        "PV of Projected Cash Flows",
        f"{result.pv_cash_flows:,.2f}",
    )

    table.add_row(
        "Terminal Value",
        f"{result.terminal_value:,.2f}",
    )

    table.add_row(
        "PV of Terminal Value",
        f"{result.pv_terminal_value:,.2f}",
    )

    table.add_row(
        "Enterprise Value",
        f"{result.enterprise_value:,.2f}",
        style="bold",
    )

    table.add_row(
        "Less: Debt",
        f"{result.debt:,.2f}",
    )

    table.add_row(
        "Add: Cash",
        f"{result.cash:,.2f}",
    )

    table.add_row(
        "Equity Value",
        f"{result.equity_value:,.2f}",
        style="bold",
    )

    table.add_row(
        "Shares Outstanding",
        f"{result.shares_outstanding:,.2f}",
    )

    table.add_row(
        "Intrinsic Share Price",
        f"{currency} {result.intrinsic_share_price:,.2f}",
        style="bold",
    )

    if result.market_share_price is not None:
        table.add_row(
            "Market Share Price",
            f"{currency} {result.market_share_price:,.2f}",
        )

    if result.implied_upside is not None:
        style = (
            "green"
            if result.implied_upside >= 0
            else "red"
        )

        table.add_row(
            "Implied Upside / Downside",
            f"{result.implied_upside:+.2%}",
            style=style,
        )

    if result.enterprise_value > 0:
        terminal_contribution = (
            result.pv_terminal_value
            / result.enterprise_value
        )

        table.add_row(
            "Terminal Value / Enterprise Value",
            f"{terminal_contribution:.2%}",
        )

    console.print(table)

    console.print(
        f"Financial amounts and share counts are in {units}; "
        "share prices are per share.",
        style="dim",
    )

    console.print(
        "Hypothetical valuation based on supplied assumptions.",
        style="dim",
    )

def export_valuation(
    result: ValuationResult,
    file_path: str | Path,
) -> Path:
    """Export valuation results to a CSV file."""

    path = Path(file_path)

    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    rows = [
        ("method", result.method),
        ("wacc", result.wacc),
        ("pv_cash_flows", result.pv_cash_flows),
        ("terminal_value", result.terminal_value),
        ("pv_terminal_value", result.pv_terminal_value),
        ("enterprise_value", result.enterprise_value),
        ("debt", result.debt),
        ("cash", result.cash),
        ("equity_value", result.equity_value),
        ("shares_outstanding", result.shares_outstanding),
        ("intrinsic_share_price", result.intrinsic_share_price),
        ("market_share_price", result.market_share_price),
        ("implied_upside", result.implied_upside),
    ]

    with path.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as file:
        writer = csv.writer(file)

        writer.writerow(["metric", "value"])
        writer.writerows(rows)

    return path
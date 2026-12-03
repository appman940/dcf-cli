
"""Discounted cash flow valuation calculations."""

from dataclasses import dataclass

from dcf.cost_of_capital import validate_number
from dcf.projections import FinancialProjection

@dataclass(frozen=True)
class ValuationResult:
    """Results of a discounted cash flow valuation."""

    method: str
    wacc: float
    projected_cash_flows: tuple[float, ...]
    discounted_cash_flows: tuple[float, ...]
    pv_cash_flows: float
    terminal_value: float
    pv_terminal_value: float
    enterprise_value: float
    debt: float
    cash: float
    equity_value: float
    shares_outstanding: float
    intrinsic_share_price: float
    market_share_price: float | None
    implied_upside: float | None

def validate_wacc(wacc: float) -> None:
    """Ensure WACC is valid for discounting."""

    validate_number("WACC", wacc)

    if wacc <= 0:
        raise ValueError("WACC must be greater than zero.")

def calculate_present_value(
    cash_flow: float,
    discount_rate: float,
    year: int,
) -> float:
    """Discount a future cash flow to its present value."""

    validate_number("Cash flow", cash_flow)
    validate_wacc(discount_rate)

    if not isinstance(year, int) or year < 0:
        raise ValueError("Year must be a nonnegative integer.")

    return cash_flow / (1 + discount_rate) ** year

def calculate_pv_cash_flows(
    cash_flows: list[float],
    wacc: float,
) -> float:
    """Calculate the present value of projected cash flows."""

    validate_wacc(wacc)

    if not cash_flows:
        raise ValueError("At least one cash flow is required.")

    return sum(
        calculate_present_value(cash_flow, wacc, year)
        for year, cash_flow in enumerate(cash_flows, start=1)
    )

def calculate_gordon_growth_tv(
    final_cash_flow: float,
    wacc: float,
    terminal_growth_rate: float,
) -> float:
    """Calculate terminal value using the Gordon Growth Model."""

    validate_number("Final cash flow", final_cash_flow)
    validate_number("Terminal growth rate", terminal_growth_rate)
    validate_wacc(wacc)

    if terminal_growth_rate <= -1:
        raise ValueError(
            "Terminal growth must be greater than -100%."
        )

    if terminal_growth_rate >= wacc:
        raise ValueError(
            "Terminal growth rate must be lower than WACC."
        )

    if final_cash_flow < 0:
        raise ValueError(
            "Gordon Growth requires a nonnegative terminal cash flow."
        )

    next_year_cash_flow = (
        final_cash_flow * (1 + terminal_growth_rate)
    )

    return next_year_cash_flow / (
        wacc - terminal_growth_rate
    )

def calculate_exit_multiple_tv(
    final_ebitda: float,
    exit_multiple: float,
) -> float:
    """Calculate terminal value using an EBITDA exit multiple."""

    validate_number("Final EBITDA", final_ebitda)
    validate_number("Exit multiple", exit_multiple)

    if final_ebitda < 0:
        raise ValueError(
            "Final EBITDA cannot be negative."
        )

    if exit_multiple <= 0:
        raise ValueError(
            "Exit multiple must be greater than zero."
        )

    return final_ebitda * exit_multiple

def calculate_enterprise_value(
    pv_cash_flows: float,
    pv_terminal_value: float,
) -> float:
    """Calculate enterprise value."""

    validate_number("PV of cash flows", pv_cash_flows)
    validate_number("PV of terminal value", pv_terminal_value)

    return pv_cash_flows + pv_terminal_value

def calculate_equity_value(
    enterprise_value: float,
    debt: float,
    cash: float,
) -> float:
    """Calculate equity value from enterprise value."""

    validate_number("Enterprise value", enterprise_value)
    validate_number("Debt", debt)
    validate_number("Cash", cash)

    if debt < 0 or cash < 0:
        raise ValueError(
            "Debt and cash cannot be negative."
        )

    return enterprise_value - debt + cash

def calculate_share_price(
    equity_value: float,
    shares_outstanding: float,
) -> float:
    """Calculate the estimated intrinsic share price."""

    validate_number("Equity value", equity_value)
    validate_number("Shares outstanding", shares_outstanding)

    if shares_outstanding <= 0:
        raise ValueError(
            "Shares outstanding must be greater than zero."
        )

    return equity_value / shares_outstanding

def calculate_upside(
    intrinsic_share_price: float,
    market_share_price: float,
) -> float:
    """Calculate implied upside or downside."""

    validate_number(
        "Intrinsic share price", intrinsic_share_price
    )
    validate_number(
        "Market share price", market_share_price
    )

    if market_share_price <= 0:
        raise ValueError(
            "Market share price must be greater than zero."
        )

    return (
        intrinsic_share_price / market_share_price
    ) - 1

def perform_valuation(
    projections: list[FinancialProjection],
    wacc: float,
    debt: float,
    cash: float,
    shares_outstanding: float,
    method: str = "gordon",
    terminal_growth_rate: float | None = None,
    exit_multiple: float | None = None,
    market_share_price: float | None = None,
) -> ValuationResult:
    """Perform a complete discounted cash flow valuation."""

    validate_wacc(wacc)

    if not projections:
        raise ValueError(
            "At least one financial projection is required."
        )

    method = method.lower()

    if method not in {"gordon", "exit"}:
        raise ValueError(
            "Method must be 'gordon' or 'exit'."
        )

    cash_flows = [
        projection.free_cash_flow
        for projection in projections
    ]

    discounted_cash_flows = [
        calculate_present_value(cash_flow, wacc, year)
        for year, cash_flow in enumerate(
            cash_flows,
            start=1,
        )
    ]

    pv_cash_flows = sum(discounted_cash_flows)

    final_projection = projections[-1]
    forecast_years = len(projections)

    if method == "gordon":
        if terminal_growth_rate is None:
            raise ValueError(
                "Gordon Growth requires a terminal growth rate."
            )

        terminal_value = calculate_gordon_growth_tv(
            final_projection.free_cash_flow,
            wacc,
            terminal_growth_rate,
        )

    else:
        if exit_multiple is None:
            raise ValueError(
                "Exit Multiple requires an exit multiple."
            )

        terminal_value = calculate_exit_multiple_tv(
            final_projection.ebitda,
            exit_multiple,
        )

    pv_terminal_value = calculate_present_value(
        terminal_value,
        wacc,
        forecast_years,
    )

    enterprise_value = calculate_enterprise_value(
        pv_cash_flows,
        pv_terminal_value,
    )

    equity_value = calculate_equity_value(
        enterprise_value,
        debt,
        cash,
    )

    intrinsic_share_price = calculate_share_price(
        equity_value,
        shares_outstanding,
    )

    implied_upside = None

    if market_share_price is not None:
        implied_upside = calculate_upside(
            intrinsic_share_price,
            market_share_price,
        )

    return ValuationResult(
        method=method,
        wacc=wacc,
        projected_cash_flows=tuple(cash_flows),
        discounted_cash_flows=tuple(discounted_cash_flows),
        pv_cash_flows=pv_cash_flows,
        terminal_value=terminal_value,
        pv_terminal_value=pv_terminal_value,
        enterprise_value=enterprise_value,
        debt=debt,
        cash=cash,
        equity_value=equity_value,
        shares_outstanding=shares_outstanding,
        intrinsic_share_price=intrinsic_share_price,
        market_share_price=market_share_price,
        implied_upside=implied_upside,
    )
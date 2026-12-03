
"""Cost of capital calculations for discounted cash flow valuations."""

import math

def validate_number(name: str, value: float) -> None:
    """Ensure a financial input is a finite number."""
    if not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number.")

def calculate_cost_of_equity(
    risk_free_rate: float,
    beta: float,
    equity_risk_premium: float,
) -> float:
    """Calculate cost of equity using CAPM."""
    validate_number("Risk-free rate", risk_free_rate)
    validate_number("Beta", beta)
    validate_number("Equity risk premium", equity_risk_premium)

    if equity_risk_premium < 0:
        raise ValueError("Equity risk premium cannot be negative.")

    return risk_free_rate + beta * equity_risk_premium

def calculate_cost_of_debt(
    pretax_cost_of_debt: float,
    tax_rate: float,
) -> float:
    """Calculate the after-tax cost of debt."""
    validate_number("Cost of debt", pretax_cost_of_debt)
    validate_number("Tax rate", tax_rate)

    if pretax_cost_of_debt < 0:
        raise ValueError("Cost of debt cannot be negative.")

    if not 0 <= tax_rate <= 1:
        raise ValueError("Tax rate must be between 0 and 1.")

    return pretax_cost_of_debt * (1 - tax_rate)

def calculate_capital_weights(
    equity_value: float,
    debt_value: float,
) -> tuple[float, float]:
    """Calculate equity and debt weights in the capital structure."""
    validate_number("Equity value", equity_value)
    validate_number("Debt value", debt_value)

    if equity_value < 0 or debt_value < 0:
        raise ValueError("Equity and debt values cannot be negative.")

    total_capital = equity_value + debt_value

    if total_capital == 0:
        raise ValueError("Total capital must be greater than zero.")

    equity_weight = equity_value / total_capital
    debt_weight = debt_value / total_capital

    return equity_weight, debt_weight

def calculate_wacc(
    equity_value: float,
    debt_value: float,
    cost_of_equity: float,
    pretax_cost_of_debt: float,
    tax_rate: float,
) -> float:
    """Calculate weighted average cost of capital."""
    validate_number("Cost of equity", cost_of_equity)

    equity_weight, debt_weight = calculate_capital_weights(
        equity_value,
        debt_value,
    )

    aftertax_cost_of_debt = calculate_cost_of_debt(
        pretax_cost_of_debt,
        tax_rate,
    )

    return (
        equity_weight * cost_of_equity
        + debt_weight * aftertax_cost_of_debt
    )
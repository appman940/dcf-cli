
"""Tests for cost of capital calculations."""

import pytest

from dcf.cost_of_capital import (
    calculate_cost_of_equity,
    calculate_cost_of_debt,
    calculate_capital_weights,
    calculate_wacc,
)

def test_calculate_cost_of_equity():
    result = calculate_cost_of_equity(
        risk_free_rate=0.045,
        beta=1.2,
        equity_risk_premium=0.05,
    )

    assert result == pytest.approx(0.105)

def test_cost_of_equity_zero_beta():
    result = calculate_cost_of_equity(0.04, 0, 0.05)

    assert result == pytest.approx(0.04)

def test_negative_equity_risk_premium():
    with pytest.raises(ValueError):
        calculate_cost_of_equity(0.04, 1.2, -0.05)

def test_calculate_cost_of_debt():
    result = calculate_cost_of_debt(0.06, 0.25)

    assert result == pytest.approx(0.045)

def test_cost_of_debt_invalid_tax_rate():
    with pytest.raises(ValueError):
        calculate_cost_of_debt(0.06, 1.5)

def test_negative_cost_of_debt():
    with pytest.raises(ValueError):
        calculate_cost_of_debt(-0.06, 0.25)

def test_calculate_capital_weights():
    equity_weight, debt_weight = calculate_capital_weights(
        800,
        200,
    )

    assert equity_weight == pytest.approx(0.80)
    assert debt_weight == pytest.approx(0.20)
    assert equity_weight + debt_weight == pytest.approx(1.0)

def test_zero_total_capital():
    with pytest.raises(ValueError):
        calculate_capital_weights(0, 0)

def test_negative_capital():
    with pytest.raises(ValueError):
        calculate_capital_weights(800, -200)

def test_calculate_wacc():
    result = calculate_wacc(
        equity_value=800,
        debt_value=200,
        cost_of_equity=0.105,
        pretax_cost_of_debt=0.06,
        tax_rate=0.25,
    )

    assert result == pytest.approx(0.093)

def test_wacc_no_debt():
    result = calculate_wacc(
        equity_value=1000,
        debt_value=0,
        cost_of_equity=0.10,
        pretax_cost_of_debt=0.06,
        tax_rate=0.25,
    )

    assert result == pytest.approx(0.10)

def test_nonfinite_input():
    with pytest.raises(ValueError):
        calculate_cost_of_equity(float("nan"), 1.2, 0.05)
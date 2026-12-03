
"""Tests for discounted cash flow valuation calculations."""

import pytest

from dcf.projections import project_financials
from dcf.valuation import (
    calculate_present_value,
    calculate_pv_cash_flows,
    calculate_gordon_growth_tv,
    calculate_exit_multiple_tv,
    calculate_enterprise_value,
    calculate_equity_value,
    calculate_share_price,
    calculate_upside,
    perform_valuation,
)

def make_projections():
    """Generate consistent financial projections for testing."""

    return project_financials(
        base_revenue=1000,
        revenue_growth_rates=[0.10, 0.08, 0.05],
        ebitda_margin=0.25,
        depreciation_rate=0.05,
        capex_rate=0.07,
        nwc_rate=0.10,
        tax_rate=0.25,
    )

def make_valuation(**overrides):
    """Perform a valuation using standard assumptions."""

    assumptions = {
        "projections": make_projections(),
        "wacc": 0.10,
        "debt": 200,
        "cash": 100,
        "shares_outstanding": 10,
        "method": "gordon",
        "terminal_growth_rate": 0.025,
        "market_share_price": 100,
    }

    assumptions.update(overrides)

    return perform_valuation(**assumptions)

def test_present_value():
    result = calculate_present_value(
        110,
        0.10,
        1,
    )

    assert result == pytest.approx(100)

def test_present_value_year_zero():
    assert calculate_present_value(
        100, 0.10, 0
    ) == pytest.approx(100)

def test_present_value_multiple_years():
    assert calculate_present_value(
        121, 0.10, 2
    ) == pytest.approx(100)

def test_negative_cash_flow():
    assert calculate_present_value(
        -110, 0.10, 1
    ) == pytest.approx(-100)

def test_invalid_discount_rate():
    with pytest.raises(ValueError):
        calculate_present_value(100, -0.10, 1)

def test_invalid_year():
    with pytest.raises(ValueError):
        calculate_present_value(100, 0.10, -1)

def test_pv_cash_flows():
    result = calculate_pv_cash_flows(
        [110, 121, 133.1],
        0.10,
    )

    assert result == pytest.approx(300)

def test_empty_cash_flows():
    with pytest.raises(ValueError):
        calculate_pv_cash_flows([], 0.10)

def test_gordon_growth_terminal_value():
    result = calculate_gordon_growth_tv(
        final_cash_flow=100,
        wacc=0.10,
        terminal_growth_rate=0.02,
    )

    assert result == pytest.approx(1275)

def test_terminal_growth_equal_to_wacc():
    with pytest.raises(ValueError):
        calculate_gordon_growth_tv(
            100, 0.10, 0.10
        )

def test_terminal_growth_greater_than_wacc():
    with pytest.raises(ValueError):
        calculate_gordon_growth_tv(
            100, 0.10, 0.12
        )

def test_negative_terminal_cash_flow():
    with pytest.raises(ValueError):
        calculate_gordon_growth_tv(
            -100, 0.10, 0.02
        )

def test_exit_multiple_terminal_value():
    result = calculate_exit_multiple_tv(
        final_ebitda=250,
        exit_multiple=12,
    )

    assert result == pytest.approx(3000)

def test_invalid_exit_multiple():
    with pytest.raises(ValueError):
        calculate_exit_multiple_tv(250, 0)

def test_negative_terminal_ebitda():
    with pytest.raises(ValueError):
        calculate_exit_multiple_tv(-250, 12)

def test_enterprise_value():
    assert calculate_enterprise_value(
        500, 1500
    ) == pytest.approx(2000)

def test_equity_value():
    assert calculate_equity_value(
        2000, 300, 100
    ) == pytest.approx(1800)

def test_negative_debt():
    with pytest.raises(ValueError):
        calculate_equity_value(
            2000, -300, 100
        )

def test_share_price():
    assert calculate_share_price(
        1800, 20
    ) == pytest.approx(90)

def test_zero_shares():
    with pytest.raises(ValueError):
        calculate_share_price(1800, 0)

def test_positive_upside():
    assert calculate_upside(
        120, 100
    ) == pytest.approx(0.20)

def test_negative_upside():
    assert calculate_upside(
        80, 100
    ) == pytest.approx(-0.20)

def test_invalid_market_price():
    with pytest.raises(ValueError):
        calculate_upside(100, 0)

def test_complete_gordon_valuation():
    result = make_valuation()

    expected_pv_fcf = (
        133 / 1.10
        + 145.64 / 1.10**2
        + 156.222 / 1.10**3
    )

    expected_tv = 156.222 * 1.025 / (0.10 - 0.025)
    expected_pv_tv = expected_tv / 1.10**3
    expected_ev = expected_pv_fcf + expected_pv_tv
    expected_equity = expected_ev - 200 + 100
    expected_price = expected_equity / 10
    expected_upside = expected_price / 100 - 1

    assert result.method == "gordon"
    assert result.wacc == pytest.approx(0.10)

    assert result.projected_cash_flows == pytest.approx(
        (133, 145.64, 156.222)
    )

    assert result.pv_cash_flows == pytest.approx(expected_pv_fcf)
    assert result.terminal_value == pytest.approx(expected_tv)
    assert result.pv_terminal_value == pytest.approx(expected_pv_tv)
    assert result.enterprise_value == pytest.approx(expected_ev)
    assert result.equity_value == pytest.approx(expected_equity)
    assert result.intrinsic_share_price == pytest.approx(expected_price)
    assert result.implied_upside == pytest.approx(expected_upside)

def test_complete_exit_multiple_valuation():
    result = make_valuation(
        method="exit",
        exit_multiple=12,
    )

    expected_pv_fcf = (
        133 / 1.10
        + 145.64 / 1.10**2
        + 156.222 / 1.10**3
    )

    expected_tv = 311.85 * 12
    expected_pv_tv = expected_tv / 1.10**3
    expected_ev = expected_pv_fcf + expected_pv_tv
    expected_equity = expected_ev - 200 + 100
    expected_price = expected_equity / 10

    assert result.method == "exit"
    assert result.terminal_value == pytest.approx(3742.2)
    assert result.pv_terminal_value == pytest.approx(expected_pv_tv)
    assert result.enterprise_value == pytest.approx(expected_ev)
    assert result.equity_value == pytest.approx(expected_equity)
    assert result.intrinsic_share_price == pytest.approx(expected_price)

def test_missing_terminal_growth():
    with pytest.raises(ValueError):
        make_valuation(
            terminal_growth_rate=None
        )

def test_missing_exit_multiple():
    with pytest.raises(ValueError):
        make_valuation(
            method="exit",
            exit_multiple=None,
        )

def test_invalid_valuation_method():
    with pytest.raises(ValueError):
        make_valuation(method="invalid")

def test_empty_projections():
    with pytest.raises(ValueError):
        make_valuation(projections=[])

def test_valuation_without_market_price():
    result = make_valuation(
        market_share_price=None
    )

    assert result.market_share_price is None
    assert result.implied_upside is None

def test_higher_wacc_reduces_valuation():
    low_wacc = make_valuation(wacc=0.08)
    high_wacc = make_valuation(wacc=0.12)

    assert (
        low_wacc.intrinsic_share_price
        > high_wacc.intrinsic_share_price
    )

def test_higher_growth_increases_valuation():
    low_growth = make_valuation(
        terminal_growth_rate=0.01
    )

    high_growth = make_valuation(
        terminal_growth_rate=0.04
    )

    assert (
        high_growth.intrinsic_share_price
        > low_growth.intrinsic_share_price
    )

"""Tests for sensitivity and scenario analysis."""

from copy import deepcopy
from pathlib import Path

import pytest

from dcf.data import load_company_data, value_company
from dcf.sensitivity import (
    generate_sensitivity,
    generate_scenarios,
)

EXAMPLE_FILE = (
    Path(__file__).resolve().parents[1]
    / "examples"
    / "company.json"
)

@pytest.fixture
def company_data():
    return load_company_data(EXAMPLE_FILE)

def test_default_sensitivity_dimensions(company_data):
    result = generate_sensitivity(company_data)

    assert len(result.wacc_values) == 5
    assert len(result.terminal_values) == 5
    assert len(result.prices) == 5
    assert all(len(row) == 5 for row in result.prices)

def test_gordon_center_matches_base(company_data):
    result = generate_sensitivity(company_data)

    expected = value_company(company_data)

    assert result.prices[2][2] == pytest.approx(
        expected.intrinsic_share_price
    )

def test_exit_center_matches_base(company_data):
    result = generate_sensitivity(
        company_data,
        method="exit",
    )

    expected = value_company(
        company_data,
        method="exit",
    )

    assert result.prices[2][2] == pytest.approx(
        expected.intrinsic_share_price
    )

def test_higher_wacc_reduces_price(company_data):
    result = generate_sensitivity(company_data)

    assert result.prices[0][2] > result.prices[4][2]

def test_higher_growth_increases_price(company_data):
    result = generate_sensitivity(company_data)

    assert result.prices[2][0] < result.prices[2][4]

def test_higher_multiple_increases_price(company_data):
    result = generate_sensitivity(
        company_data,
        method="exit",
    )

    assert result.prices[2][0] < result.prices[2][4]

def test_invalid_growth_combination(company_data):
    result = generate_sensitivity(
        company_data,
        wacc_values=[0.05],
        terminal_values=[0.02, 0.05, 0.06],
    )

    assert result.prices[0][0] is not None
    assert result.prices[0][1] is None
    assert result.prices[0][2] is None

def test_invalid_exit_multiple(company_data):
    result = generate_sensitivity(
        company_data,
        method="exit",
        wacc_values=[0.10],
        terminal_values=[-2, 0, 12],
    )

    assert result.prices[0][0] is None
    assert result.prices[0][1] is None
    assert result.prices[0][2] is not None

def test_custom_sensitivity_dimensions(company_data):
    result = generate_sensitivity(
        company_data,
        wacc_values=[0.08, 0.10],
        terminal_values=[0.01, 0.02, 0.03],
    )

    assert len(result.prices) == 2
    assert len(result.prices[0]) == 3

def test_custom_sensitivity_matches_valuation(company_data):
    result = generate_sensitivity(
        company_data,
        wacc_values=[0.10],
        terminal_values=[0.03],
    )

    expected = value_company(
        company_data,
        wacc_override=0.10,
        growth_override=0.03,
    )

    assert result.prices[0][0] == pytest.approx(
        expected.intrinsic_share_price
    )

def test_empty_sensitivity_range(company_data):
    with pytest.raises(ValueError):
        generate_sensitivity(
            company_data,
            wacc_values=[],
        )

def test_invalid_sensitivity_method(company_data):
    with pytest.raises(ValueError):
        generate_sensitivity(
            company_data,
            method="invalid",
        )

def test_scenario_count(company_data):
    results = generate_scenarios(company_data)

    assert len(results) == 3

    assert [s.name for s in results] == [
        "Bear",
        "Base",
        "Bull",
    ]

def test_scenario_ordering(company_data):
    bear, base, bull = generate_scenarios(company_data)

    assert (
        bear.valuation.intrinsic_share_price
        < base.valuation.intrinsic_share_price
        < bull.valuation.intrinsic_share_price
    )

def test_base_scenario_matches_valuation(company_data):
    results = generate_scenarios(company_data)

    expected = value_company(company_data)

    assert results[1].valuation.intrinsic_share_price == (
        pytest.approx(expected.intrinsic_share_price)
    )

def test_exit_scenario_ordering(company_data):
    bear, base, bull = generate_scenarios(
        company_data,
        method="exit",
    )

    assert (
        bear.valuation.intrinsic_share_price
        < base.valuation.intrinsic_share_price
        < bull.valuation.intrinsic_share_price
    )

def test_scenario_wacc_ordering(company_data):
    bear, base, bull = generate_scenarios(company_data)

    assert (
        bear.valuation.wacc
        > base.valuation.wacc
        > bull.valuation.wacc
    )

def test_sensitivity_does_not_modify_data(company_data):
    original = deepcopy(company_data)

    generate_sensitivity(company_data)

    assert company_data == original

def test_scenarios_do_not_modify_data(company_data):
    original = deepcopy(company_data)

    generate_scenarios(company_data)

    assert company_data == original

def test_invalid_scenario_assumptions(company_data):
    company_data["projections"]["ebitda_margin"] = 0.99

    with pytest.raises(ValueError, match="Bull scenario"):
        generate_scenarios(
            company_data,
            method="exit",
        )
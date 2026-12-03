
"""Tests for company data loading and processing."""

import json
from pathlib import Path

import pytest

from dcf.data import (
    load_company_data,
    validate_company_data,
    build_projections,
    build_wacc,
    value_company,
)

EXAMPLE_FILE = (
    Path(__file__).resolve().parents[1]
    / "examples"
    / "company.json"
)

@pytest.fixture
def company_data():
    """Load fresh example company data for each test."""
    return load_company_data(EXAMPLE_FILE)

def test_load_company_data():
    data = load_company_data(EXAMPLE_FILE)

    assert data["ticker"] == "EXMP"
    assert data["financials"]["base_revenue"] == 1000

def test_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_company_data(tmp_path / "missing.json")

def test_invalid_json(tmp_path):
    file = tmp_path / "invalid.json"

    file.write_text(
        "{invalid json}",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="Invalid JSON"):
        load_company_data(file)

def test_invalid_json_structure(tmp_path):
    file = tmp_path / "invalid.json"

    file.write_text(
        json.dumps([1, 2, 3]),
        encoding="utf-8",
    )

    with pytest.raises(ValueError):
        load_company_data(file)

def test_missing_section(company_data):
    del company_data["financials"]

    with pytest.raises(
        ValueError,
        match="Missing required section",
    ):
        validate_company_data(company_data)

def test_missing_field(company_data):
    del company_data["financials"]["base_revenue"]

    with pytest.raises(
        ValueError,
        match="Missing required field",
    ):
        validate_company_data(company_data)

def test_invalid_numeric_field(company_data):
    company_data["financials"]["base_revenue"] = "abc"

    with pytest.raises(
        ValueError,
        match="finite number",
    ):
        validate_company_data(company_data)

def test_boolean_numeric_field(company_data):
    company_data["financials"]["debt"] = True

    with pytest.raises(ValueError):
        validate_company_data(company_data)

def test_nonfinite_number(company_data):
    company_data["financials"]["debt"] = float("nan")

    with pytest.raises(ValueError):
        validate_company_data(company_data)

def test_empty_growth_rates(company_data):
    company_data["projections"][
        "revenue_growth_rates"
    ] = []

    with pytest.raises(ValueError):
        validate_company_data(company_data)

def test_invalid_growth_rate_type(company_data):
    company_data["projections"][
        "revenue_growth_rates"
    ] = [0.10, "invalid"]

    with pytest.raises(ValueError):
        validate_company_data(company_data)

def test_invalid_ticker(company_data):
    company_data["ticker"] = ""

    with pytest.raises(ValueError):
        validate_company_data(company_data)

def test_invalid_units(company_data):
    company_data["units"] = "incorrect"

    with pytest.raises(ValueError):
        validate_company_data(company_data)

def test_build_projections(company_data):
    projections = build_projections(company_data)

    assert len(projections) == 5

    assert projections[0].revenue == pytest.approx(
        1150
    )

    assert projections[0].free_cash_flow == pytest.approx(
        134.5
    )

def test_build_wacc(company_data):
    expected_cost_of_equity = 0.045 + 1.2 * 0.05

    expected_wacc = (
        (1500 / 1700) * expected_cost_of_equity
        + (200 / 1700) * 0.06 * (1 - 0.25)
    )

    assert build_wacc(
        company_data
    ) == pytest.approx(expected_wacc)

def test_gordon_valuation(company_data):
    result = value_company(
        company_data,
        method="gordon",
    )

    assert result.method == "gordon"
    assert result.intrinsic_share_price > 0

    assert result.enterprise_value == pytest.approx(
        result.pv_cash_flows
        + result.pv_terminal_value
    )

def test_exit_valuation(company_data):
    result = value_company(
        company_data,
        method="exit",
    )

    projections = build_projections(company_data)

    assert result.method == "exit"

    assert result.terminal_value == pytest.approx(
        projections[-1].ebitda * 12
    )

def test_wacc_override(company_data):
    result = value_company(
        company_data,
        wacc_override=0.12,
    )

    assert result.wacc == pytest.approx(0.12)

def test_growth_override(company_data):
    low = value_company(
        company_data,
        growth_override=0.01,
    )

    high = value_company(
        company_data,
        growth_override=0.04,
    )

    assert (
        high.intrinsic_share_price
        > low.intrinsic_share_price
    )

def test_multiple_override(company_data):
    low = value_company(
        company_data,
        method="exit",
        multiple_override=8,
    )

    high = value_company(
        company_data,
        method="exit",
        multiple_override=15,
    )

    assert (
        high.intrinsic_share_price
        > low.intrinsic_share_price
    )

def test_invalid_financial_assumption(company_data):
    company_data["financials"]["shares_outstanding"] = 0

    with pytest.raises(ValueError):
        value_company(company_data)

def test_optional_market_price(company_data):
    del company_data["financials"]["market_share_price"]

    result = value_company(company_data)

    assert result.market_share_price is None
    assert result.implied_upside is None

def test_original_assumptions_unchanged(company_data):
    original_growth = company_data[
        "terminal_value"
    ]["terminal_growth_rate"]

    value_company(
        company_data,
        growth_override=0.04,
    )

    assert company_data[
        "terminal_value"
    ]["terminal_growth_rate"] == original_growth
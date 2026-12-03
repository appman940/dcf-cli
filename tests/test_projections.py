
"""Tests for financial projections and free cash flow."""

import pytest

from dcf.projections import (
    calculate_ufcf,
    project_financials,
)

def make_projections(**overrides):
    """Create projections using standard test assumptions."""

    assumptions = {
        "base_revenue": 1000,
        "revenue_growth_rates": [0.10, 0.08, 0.05],
        "ebitda_margin": 0.25,
        "depreciation_rate": 0.05,
        "capex_rate": 0.07,
        "nwc_rate": 0.10,
        "tax_rate": 0.25,
    }

    assumptions.update(overrides)

    return project_financials(**assumptions)

def test_calculate_ufcf():
    result = calculate_ufcf(
        ebit=200,
        tax_rate=0.25,
        depreciation=50,
        capex=70,
        change_in_nwc=10,
    )

    assert result == pytest.approx(120)

def test_projection_length():
    projections = make_projections()

    assert len(projections) == 3

def test_revenue_projection():
    projections = make_projections()

    assert projections[0].revenue == pytest.approx(1100)
    assert projections[1].revenue == pytest.approx(1188)
    assert projections[2].revenue == pytest.approx(1247.4)

def test_ebitda_projection():
    projection = make_projections()[0]

    assert projection.ebitda == pytest.approx(275)

def test_depreciation_projection():
    projection = make_projections()[0]

    assert projection.depreciation == pytest.approx(55)

def test_ebit_projection():
    projection = make_projections()[0]

    assert projection.ebit == pytest.approx(220)

def test_nopat_projection():
    projection = make_projections()[0]

    assert projection.nopat == pytest.approx(165)

def test_capex_projection():
    projection = make_projections()[0]

    assert projection.capex == pytest.approx(77)

def test_working_capital_change():
    projection = make_projections()[0]

    assert projection.net_working_capital == pytest.approx(110)
    assert projection.change_in_nwc == pytest.approx(10)

def test_projected_free_cash_flow():
    projection = make_projections()[0]

    assert projection.free_cash_flow == pytest.approx(133)

def test_negative_revenue_growth():
    projection = make_projections(
        revenue_growth_rates=[-0.10]
    )[0]

    assert projection.revenue == pytest.approx(900)
    assert projection.change_in_nwc == pytest.approx(-10)

def test_negative_ebit():
    result = calculate_ufcf(
        ebit=-100,
        tax_rate=0.25,
        depreciation=20,
        capex=30,
        change_in_nwc=0,
    )

    assert result == pytest.approx(-110)

def test_custom_base_working_capital():
    projection = make_projections(base_nwc=80)[0]

    assert projection.change_in_nwc == pytest.approx(30)
    assert projection.free_cash_flow == pytest.approx(113)

def test_invalid_base_revenue():
    with pytest.raises(ValueError):
        make_projections(base_revenue=-100)

def test_invalid_growth_rate():
    with pytest.raises(ValueError):
        make_projections(revenue_growth_rates=[-1.5])

def test_empty_projection_period():
    with pytest.raises(ValueError):
        make_projections(revenue_growth_rates=[])

def test_invalid_tax_rate():
    with pytest.raises(ValueError):
        make_projections(tax_rate=1.5)

def test_negative_capex_rate():
    with pytest.raises(ValueError):
        make_projections(capex_rate=-0.05)

def test_negative_working_capital():
    projection = make_projections(nwc_rate=-0.10)[0]

    assert projection.change_in_nwc == pytest.approx(-10)
    assert projection.free_cash_flow == pytest.approx(153)
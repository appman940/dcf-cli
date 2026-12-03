
"""Financial projections and unlevered free cash flow calculations."""

from dataclasses import dataclass

from dcf.cost_of_capital import validate_number

@dataclass(frozen=True)
class FinancialProjection:
    """Financial results for a single forecast year."""

    year: int
    revenue: float
    revenue_growth: float
    ebitda: float
    depreciation: float
    ebit: float
    taxes: float
    nopat: float
    capex: float
    net_working_capital: float
    change_in_nwc: float
    free_cash_flow: float

def calculate_ufcf(
    ebit: float,
    tax_rate: float,
    depreciation: float,
    capex: float,
    change_in_nwc: float,
) -> float:
    """Calculate unlevered free cash flow."""

    inputs = {
        "EBIT": ebit,
        "Tax rate": tax_rate,
        "Depreciation": depreciation,
        "CapEx": capex,
        "Change in NWC": change_in_nwc,
    }

    for name, value in inputs.items():
        validate_number(name, value)

    if not 0 <= tax_rate <= 1:
        raise ValueError("Tax rate must be between 0 and 1.")

    if depreciation < 0 or capex < 0:
        raise ValueError("Depreciation and CapEx cannot be negative.")

    taxes = max(ebit, 0) * tax_rate
    nopat = ebit - taxes

    return nopat + depreciation - capex - change_in_nwc

def project_financials(
    base_revenue: float,
    revenue_growth_rates: list[float],
    ebitda_margin: float,
    depreciation_rate: float,
    capex_rate: float,
    nwc_rate: float,
    tax_rate: float,
    base_nwc: float | None = None,
) -> list[FinancialProjection]:
    """Generate annual financial projections."""

    assumptions = {
        "Base revenue": base_revenue,
        "EBITDA margin": ebitda_margin,
        "Depreciation rate": depreciation_rate,
        "CapEx rate": capex_rate,
        "NWC rate": nwc_rate,
        "Tax rate": tax_rate,
    }

    for name, value in assumptions.items():
        validate_number(name, value)

    if base_revenue <= 0:
        raise ValueError("Base revenue must be greater than zero.")

    if not revenue_growth_rates:
        raise ValueError("At least one forecast year is required.")

    if ebitda_margin > 1:
        raise ValueError("EBITDA margin cannot exceed 100%.")

    for name, rate in {
        "Depreciation rate": depreciation_rate,
        "CapEx rate": capex_rate,
    }.items():
        if rate < 0:
            raise ValueError(f"{name} cannot be negative.")

    if not 0 <= tax_rate <= 1:
        raise ValueError("Tax rate must be between 0 and 1.")

    if base_nwc is not None:
        validate_number("Base NWC", base_nwc)

    projections = []

    previous_revenue = base_revenue
    previous_nwc = (
        base_revenue * nwc_rate
        if base_nwc is None
        else base_nwc
    )

    for year, growth_rate in enumerate(
        revenue_growth_rates,
        start=1,
    ):
        validate_number("Revenue growth rate", growth_rate)

        if growth_rate <= -1:
            raise ValueError(
                "Revenue growth must be greater than -100%."
            )

        revenue = previous_revenue * (1 + growth_rate)

        ebitda = revenue * ebitda_margin
        depreciation = revenue * depreciation_rate
        ebit = ebitda - depreciation

        taxes = max(ebit, 0) * tax_rate
        nopat = ebit - taxes

        capex = revenue * capex_rate
        net_working_capital = revenue * nwc_rate

        change_in_nwc = net_working_capital - previous_nwc

        free_cash_flow = calculate_ufcf(
            ebit,
            tax_rate,
            depreciation,
            capex,
            change_in_nwc,
        )

        projections.append(
            FinancialProjection(
                year=year,
                revenue=revenue,
                revenue_growth=growth_rate,
                ebitda=ebitda,
                depreciation=depreciation,
                ebit=ebit,
                taxes=taxes,
                nopat=nopat,
                capex=capex,
                net_working_capital=net_working_capital,
                change_in_nwc=change_in_nwc,
                free_cash_flow=free_cash_flow,
            )
        )

        previous_revenue = revenue
        previous_nwc = net_working_capital

    return projections
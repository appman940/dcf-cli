
"""Sensitivity and scenario analysis for DCF valuations."""

from copy import deepcopy
from dataclasses import dataclass

from dcf.data import build_wacc, value_company
from dcf.valuation import ValuationResult

@dataclass(frozen=True)
class SensitivityResult:
    """Results of a two-variable valuation sensitivity analysis."""

    method: str
    wacc_values: tuple[float, ...]
    terminal_values: tuple[float, ...]
    prices: tuple[tuple[float | None, ...], ...]

@dataclass(frozen=True)
class ScenarioResult:
    """Valuation results for an individual scenario."""

    name: str
    growth_adjustment: float
    margin_adjustment: float
    wacc_adjustment: float
    valuation: ValuationResult

def generate_sensitivity(
    data: dict,
    method: str = "gordon",
    wacc_values: list[float] | None = None,
    terminal_values: list[float] | None = None,
) -> SensitivityResult:
    """Calculate intrinsic prices across valuation assumptions."""

    if method not in {"gordon", "exit"}:
        raise ValueError("Method must be 'gordon' or 'exit'.")

    base_wacc = build_wacc(data)

    if wacc_values is None:
        wacc_values = [
            base_wacc + offset
            for offset in [-0.02, -0.01, 0, 0.01, 0.02]
        ]

    if terminal_values is None:
        if method == "gordon":
            base_growth = data["terminal_value"][
                "terminal_growth_rate"
            ]

            terminal_values = [
                base_growth + offset
                for offset in [-0.01, -0.005, 0, 0.005, 0.01]
            ]

        else:
            base_multiple = data["terminal_value"][
                "exit_multiple"
            ]

            terminal_values = [
                base_multiple + offset
                for offset in [-4, -2, 0, 2, 4]
            ]

    if not wacc_values or not terminal_values:
        raise ValueError("Sensitivity ranges cannot be empty.")

    # Verify that the original company assumptions are valid.
    value_company(data, method=method)

    rows = []

    for wacc in wacc_values:
        row = []

        for terminal in terminal_values:
            try:
                if method == "gordon":
                    result = value_company(
                        data,
                        method="gordon",
                        wacc_override=wacc,
                        growth_override=terminal,
                    )

                else:
                    result = value_company(
                        data,
                        method="exit",
                        wacc_override=wacc,
                        multiple_override=terminal,
                    )

                row.append(result.intrinsic_share_price)

            except ValueError:
                # Invalid combinations are displayed as N/A.
                row.append(None)

        rows.append(tuple(row))

    return SensitivityResult(
        method=method,
        wacc_values=tuple(wacc_values),
        terminal_values=tuple(terminal_values),
        prices=tuple(rows),
    )

def generate_scenarios(
    data: dict,
    method: str = "gordon",
) -> list[ScenarioResult]:
    """Compare bear, base, and bull case valuations."""

    base_wacc = build_wacc(data)

    assumptions = [
        ("Bear", -0.03, -0.03, 0.01),
        ("Base", 0.0, 0.0, 0.0),
        ("Bull", 0.03, 0.03, -0.01),
    ]

    results = []

    for name, growth_adj, margin_adj, wacc_adj in assumptions:

        scenario_data = deepcopy(data)

        projections = scenario_data["projections"]

        projections["revenue_growth_rates"] = [
            rate + growth_adj
            for rate in projections["revenue_growth_rates"]
        ]

        projections["ebitda_margin"] += margin_adj

        try:
            valuation = value_company(
                scenario_data,
                method=method,
                wacc_override=base_wacc + wacc_adj,
            )

        except ValueError as error:
            raise ValueError(
                f"{name} scenario is invalid: {error}"
            ) from error

        results.append(
            ScenarioResult(
                name=name,
                growth_adjustment=growth_adj,
                margin_adjustment=margin_adj,
                wacc_adjustment=wacc_adj,
                valuation=valuation,
            )
        )

    return results
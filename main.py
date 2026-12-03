
"""Command-line interface for DCF valuation."""

import argparse

from rich.console import Console

from dcf.data import (
    load_company_data,
    build_projections,
    value_company,
)

from dcf.reporting import (
    display_projections,
    display_valuation,
    export_valuation,
    display_sensitivity,
    display_scenarios,
)

from dcf.sensitivity import (
    generate_sensitivity,
    generate_scenarios,
)

def build_parser() -> argparse.ArgumentParser:
    """Create the command-line argument parser."""

    parser = argparse.ArgumentParser(
        prog="dcf-cli",
        description=(
            "A command-line application for discounted "
            "cash flow valuation and financial analysis."
        ),
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True,
    )

    value_parser = subparsers.add_parser(
        "value",
        help="Perform a DCF valuation.",
    )

    sensitivity_parser = subparsers.add_parser(
        "sensitivity",
        help="Perform valuation sensitivity analysis.",
    )

    scenario_parser = subparsers.add_parser(
        "scenario",
        help="Compare bear, base, and bull cases.",
    )

    for subparser in (
        value_parser,
        sensitivity_parser,
        scenario_parser,
    ):
        subparser.add_argument(
            "--file",
            required=True,
            help="Path to the company JSON assumptions file.",
        )

        subparser.add_argument(
            "--method",
            choices=["gordon", "exit"],
            default="gordon",
            help="Terminal value method (default: gordon).",
        )

    value_parser.add_argument(
        "--wacc",
        type=float,
        default=None,
        help="Override WACC as a decimal, such as 0.10.",
    )

    value_parser.add_argument(
        "--growth",
        type=float,
        default=None,
        help="Override terminal growth, such as 0.025.",
    )

    value_parser.add_argument(
        "--multiple",
        type=float,
        default=None,
        help="Override the EV/EBITDA exit multiple.",
    )

    value_parser.add_argument(
        "--export",
        default=None,
        help="Export valuation results to a CSV file.",
    )

    value_parser.add_argument(
        "--summary-only",
        action="store_true",
        help="Hide the detailed financial projection table.",
    )

    sensitivity_parser.add_argument(
        "--wacc-values",
        type=float,
        nargs="+",
        default=None,
        help="Custom WACC sensitivity values as decimals.",
    )

    sensitivity_parser.add_argument(
        "--terminal-values",
        type=float,
        nargs="+",
        default=None,
        help="Custom terminal growth rates or exit multiples.",
    )

    return parser

def main(argv: list[str] | None = None) -> int:
    """Run the DCF command-line application."""

    parser = build_parser()
    args = parser.parse_args(argv)

    console = Console()
    error_console = Console(stderr=True)

    try:

        if args.command == "value":

            if args.method == "gordon" and args.multiple is not None:
                raise ValueError(
                    "--multiple requires the exit valuation method."
                )

            if args.method == "exit" and args.growth is not None:
                raise ValueError(
                    "--growth requires the Gordon Growth method."
                )

        data = load_company_data(args.file)

        console.print()
        console.print(
            "DCF-CLI | Discounted Cash Flow Valuation",
            style="bold cyan",
        )

        console.print(
            f"{data['company_name']} ({data['ticker']})",
            style="bold",
            markup=False,
        )

        console.print()

        if args.command == "value":

            result = value_company(
                data=data,
                method=args.method,
                wacc_override=args.wacc,
                growth_override=args.growth,
                multiple_override=args.multiple,
            )

            if not args.summary_only:

                projections = build_projections(data)

                display_projections(
                    projections=projections,
                    currency=data["currency"],
                    units=data["units"],
                    console=console,
                )

                console.print()

            display_valuation(
                data=data,
                result=result,
                console=console,
            )

            if args.export is not None:

                output_path = export_valuation(
                    result=result,
                    file_path=args.export,
                )

                console.print(
                    f"\nResults exported to: {output_path}",
                    style="green",
                    markup=False,
                )

        elif args.command == "sensitivity":

            result = generate_sensitivity(
                data=data,
                method=args.method,
                wacc_values=args.wacc_values,
                terminal_values=args.terminal_values,
            )

            display_sensitivity(
                result=result,
                currency=data["currency"],
                console=console,
            )

        elif args.command == "scenario":

            scenarios = generate_scenarios(
                data=data,
                method=args.method,
            )

            display_scenarios(
                scenarios=scenarios,
                currency=data["currency"],
                console=console,
            )

        return 0

    except (ValueError, OSError, OverflowError) as error:

        error_console.print(
            f"Error: {error}",
            style="bold red",
            markup=False,
        )

        return 1

if __name__ == "__main__":
    raise SystemExit(main())
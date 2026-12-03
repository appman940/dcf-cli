
"""End-to-end tests for the DCF command-line interface."""

import csv
from pathlib import Path

import pytest

from main import main
from dcf.data import load_company_data, value_company

EXAMPLE_FILE = str(
    Path(__file__).resolve().parents[1]
    / "examples"
    / "company.json"
)

def test_gordon_cli(capsys):
    exit_code = main([
        "value",
        "--file", EXAMPLE_FILE,
        "--method", "gordon",
    ])

    captured = capsys.readouterr()

    assert exit_code == 0
    assert "Example Technologies" in captured.out
    assert "Gordon Growth" in captured.out

def test_exit_multiple_cli(capsys):
    exit_code = main([
        "value",
        "--file", EXAMPLE_FILE,
        "--method", "exit",
    ])

    captured = capsys.readouterr()

    assert exit_code == 0
    assert "Exit Multiple" in captured.out

def test_wacc_override_cli(capsys):
    exit_code = main([
        "value",
        "--file", EXAMPLE_FILE,
        "--wacc", "0.12",
    ])

    captured = capsys.readouterr()

    assert exit_code == 0
    assert "12.00%" in captured.out

def test_growth_override_cli():
    exit_code = main([
        "value",
        "--file", EXAMPLE_FILE,
        "--growth", "0.03",
    ])

    assert exit_code == 0

def test_exit_multiple_override_cli():
    exit_code = main([
        "value",
        "--file", EXAMPLE_FILE,
        "--method", "exit",
        "--multiple", "15",
    ])

    assert exit_code == 0

def test_summary_only_cli(capsys):
    exit_code = main([
        "value",
        "--file", EXAMPLE_FILE,
        "--summary-only",
    ])

    captured = capsys.readouterr()

    assert exit_code == 0
    assert "DCF Valuation Summary" in captured.out
    assert "Financial Projections" not in captured.out

def test_csv_export(tmp_path):
    output_file = tmp_path / "results" / "valuation.csv"

    exit_code = main([
        "value",
        "--file", EXAMPLE_FILE,
        "--export", str(output_file),
    ])

    assert exit_code == 0
    assert output_file.is_file()

    with output_file.open(
        newline="",
        encoding="utf-8",
    ) as file:
        reader = csv.DictReader(file)

        results = {
            row["metric"]: row["value"]
            for row in reader
        }

    expected = value_company(
        load_company_data(EXAMPLE_FILE)
    )

    assert results["method"] == "gordon"

    assert float(
        results["intrinsic_share_price"]
    ) == pytest.approx(
        expected.intrinsic_share_price
    )

def test_missing_file_cli(tmp_path, capsys):
    exit_code = main([
        "value",
        "--file", str(tmp_path / "missing.json"),
    ])

    captured = capsys.readouterr()

    assert exit_code == 1
    assert "Error:" in captured.err
    assert "not found" in captured.err

def test_invalid_json_cli(tmp_path, capsys):
    invalid_file = tmp_path / "invalid.json"

    invalid_file.write_text(
        "{invalid json}",
        encoding="utf-8",
    )

    exit_code = main([
        "value",
        "--file", str(invalid_file),
    ])

    captured = capsys.readouterr()

    assert exit_code == 1
    assert "Invalid JSON" in captured.err

def test_invalid_terminal_growth_cli(capsys):
    exit_code = main([
        "value",
        "--file", EXAMPLE_FILE,
        "--wacc", "0.08",
        "--growth", "0.10",
    ])

    captured = capsys.readouterr()

    assert exit_code == 1
    assert "lower than WACC" in captured.err

def test_invalid_wacc_cli(capsys):
    exit_code = main([
        "value",
        "--file", EXAMPLE_FILE,
        "--wacc", "-0.10",
    ])

    captured = capsys.readouterr()

    assert exit_code == 1
    assert "WACC must be greater than zero" in captured.err

def test_invalid_method_cli():
    with pytest.raises(SystemExit) as error:
        main([
            "value",
            "--file", EXAMPLE_FILE,
            "--method", "invalid",
        ])

    assert error.value.code == 2

def test_missing_required_file_cli():
    with pytest.raises(SystemExit) as error:
        main(["value"])

    assert error.value.code == 2

def test_help_cli(capsys):
    with pytest.raises(SystemExit) as error:
        main(["--help"])

    captured = capsys.readouterr()

    assert error.value.code == 0
    assert "usage:" in captured.out

def test_incompatible_multiple_flag(capsys):
    exit_code = main([
        "value",
        "--file", EXAMPLE_FILE,
        "--method", "gordon",
        "--multiple", "12",
    ])

    captured = capsys.readouterr()

    assert exit_code == 1
    assert "--multiple requires" in captured.err

def test_incompatible_growth_flag(capsys):
    exit_code = main([
        "value",
        "--file", EXAMPLE_FILE,
        "--method", "exit",
        "--growth", "0.03",
    ])

    captured = capsys.readouterr()

    assert exit_code == 1
    assert "--growth requires" in captured.err


def test_gordon_sensitivity_cli(capsys):
    exit_code = main([
        "sensitivity",
        "--file", EXAMPLE_FILE,
        "--method", "gordon",
    ])

    captured = capsys.readouterr()

    assert exit_code == 0
    assert "Sensitivity Analysis" in captured.out

def test_exit_sensitivity_cli(capsys):
    exit_code = main([
        "sensitivity",
        "--file", EXAMPLE_FILE,
        "--method", "exit",
    ])

    captured = capsys.readouterr()

    assert exit_code == 0
    assert "Exit Multiple" in captured.out

def test_custom_sensitivity_cli(capsys):
    exit_code = main([
        "sensitivity",
        "--file", EXAMPLE_FILE,
        "--wacc-values", "0.08", "0.10",
        "--terminal-values", "0.02", "0.03",
    ])

    captured = capsys.readouterr()

    assert exit_code == 0
    assert "8.00%" in captured.out
    assert "10.00%" in captured.out

def test_sensitivity_invalid_combination_cli(capsys):
    exit_code = main([
        "sensitivity",
        "--file", EXAMPLE_FILE,
        "--wacc-values", "0.05",
        "--terminal-values", "0.06",
    ])

    captured = capsys.readouterr()

    assert exit_code == 0
    assert "N/A" in captured.out

def test_scenario_cli(capsys):
    exit_code = main([
        "scenario",
        "--file", EXAMPLE_FILE,
    ])

    captured = capsys.readouterr()

    assert exit_code == 0
    assert "Scenario Analysis" in captured.out
    assert "Bear" in captured.out
    assert "Base" in captured.out
    assert "Bull" in captured.out

def test_exit_scenario_cli():
    exit_code = main([
        "scenario",
        "--file", EXAMPLE_FILE,
        "--method", "exit",
    ])

    assert exit_code == 0
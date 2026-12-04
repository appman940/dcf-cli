# AGENTS.md

## Project Overview

DCF-CLI is a Python command-line application that performs
discounted cash flow valuations using user-provided financial
assumptions. It supports Gordon Growth and Exit Multiple
terminal valuation methods to calculate enterprise value,
equity value, and estimated intrinsic share prices.

This project was originally developed for the IS 4010
final capstone at the University of Cincinnati.

## Setup and Installation

The project uses Python 3.12 and uv for dependency management.

Install dependencies:

```bash
uv sync --locked --dev
```

Run the application:

```bash
uv run python main.py value --file examples/company.json
```

Display available commands and arguments:

```bash
uv run python main.py --help
```

## Testing

Run the complete test suite:

```bash
uv run python -m pytest -v
```

Run tests for an individual module:

```bash
uv run python -m pytest tests/test_valuation.py -v
```

All existing tests should pass before committing changes.
New functionality should include corresponding tests.

GitHub Actions automatically runs the test suite whenever
changes are pushed to the main branch.

## Project Structure

- main.py: Command-line arguments and application execution.
- dcf/cost_of_capital.py: CAPM, cost of debt, and WACC.
- dcf/projections.py: Financial projections and free cash flow.
- dcf/valuation.py: DCF and terminal valuation calculations.
- dcf/data.py: JSON loading and financial input validation.
- dcf/reporting.py: Terminal formatting and CSV exports.
- examples/company.json: Example company financial assumptions.
- tests/: Automated tests for application functionality.
- .github/workflows/ci.yml: Continuous integration workflow.
- pyproject.toml: Project configuration and dependencies.
- uv.lock: Locked dependency versions.
- README.md: Installation and usage documentation.
- AI_USAGE.md: Historical disclosure of AI assistance.

## Coding Conventions

- Follow PEP 8 Python coding conventions.
- Use snake_case for functions and variables.
- Use PascalCase for classes.
- Include type hints and descriptive docstrings.
- Keep functions focused on individual responsibilities.
- Separate financial calculations from terminal reporting.
- Avoid unnecessary dependencies and code complexity.
- Handle invalid inputs with clear error messages.

## Financial Conventions

- Represent percentages as decimals, such as 0.10 for 10%.
- Maintain consistent monetary and share count units.
- Use WACC to discount unlevered free cash flows.
- Use annual end-of-year cash flow discounting.
- Avoid rounding intermediate financial calculations.
- Terminal growth must be lower than WACC.
- Distinguish enterprise value from equity value.
- Independently verify expected financial test results.

## Git Conventions

Make small, focused commits with descriptive messages.

Examples:

- Implement financial projection calculations
- Add terminal valuation tests
- Fix invalid financial input handling
- Update application documentation

Run the test suite before committing and verify that
GitHub Actions passes after pushing.

Do not commit virtual environments, API credentials,
Python caches, or generated valuation reports.

## Restrictions

- Do not change financial formulas without justification.
- Do not remove input validation to bypass errors.
- Do not change test assertions simply to make tests pass.
- Do not introduce external APIs without approval.
- Do not add automated trading or brokerage functionality.
- Do not fabricate financial data or test results.
- Do not rewrite Git history without authorization.
- Do not modify historical AI disclosures to conceal errors.
- Preserve the original academic release once it is tagged.

## Future Development

The initial academic version should remain stable.
Additional financial functionality may be developed
after the university submission for personal use.

Future improvements may include SEC EDGAR integration,
historical financial analysis, industry benchmarking,
sensitivity analysis, and integration with a larger
portfolio management application.

Prioritize financial accuracy, maintainability, and
meaningful automated tests over unnecessary features.

Update README.md whenever functionality, dependencies,
or usage instructions change.

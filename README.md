# DCF-CLI

A Python command-line application for discounted cash flow
(DCF) valuation and financial analysis.

## Overview

DCF-CLI is a financial valuation tool designed to estimate
the intrinsic share price of a company using projected
unlevered free cash flows. The application allows users to
enter financial and operating assumptions through a JSON
file and perform valuations using either the Gordon Growth
Model or the Exit Multiple Method.

This project was developed as a portfolio piece for my self 
trading demo portfolio that I have been working on for 3 months.
I have altered it slightly to work for my IS4010 final project.

## How to use

To perform valuations, navigate bash to the repo the project is
stored in. The bash line will look like this:
uv run python main.py value --file examples/company.json --method gordon
this is for the gordon growth model.
uv run python main.py value --file examples/company.json --method exit
this is for the exit multiple model.
To override WACC, or weighted average cost of capital, input this
uv run python main.py value --file examples/company.json --wacc 0.10 --growth 0.03
the wacc assumption can be changed from the placeholder 10% and growth from the 3%
To export the csv files of the code, run
uv run python main.py value --file examples/company.json --export output/valuation.csv
To view other available commands run 
uv run python main.py --help
to view other available valuation arguments, enter
uv run python main.py value --help
to make a new company to valuate, enter
cp examples/company.json examples/new_company.json
edit the new file and run
uv run python main.py value --file examples/new_company.json

## Features

- Capital Asset Pricing Model (CAPM)
- Weighted Average Cost of Capital (WACC)
- Multi-year financial projections
- Unlevered free cash flow calculations
- Gordon Growth terminal valuation
- Exit Multiple terminal valuation
- Enterprise and equity valuation
- Intrinsic share price estimation
- Implied upside and downside calculations
- Sensitivity analysis
- Bear, base, and bull scenario analysis
- CSV export of valuation results
- Financial assumption validation
- Automated testing and continuous integration

## Technologies

- Python 3.12
- argparse
- Rich
- JSON
- CSV
- pytest
- uv
- GitHub Actions

## Installation

### Prerequisites

- Git
- Python 3.12
- uv package manager

Installation instructions for uv are available at:
https://docs.astral.sh/uv/

### Clone the repository

```sh
git clone https://github.com/appman940/dcf-cli.git
cd dcf-cli
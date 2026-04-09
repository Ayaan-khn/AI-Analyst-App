# Data Insight Web App

Data Insight Web App is a Flask-based web tool for uploading CSV, Excel, and JSON datasets, cleaning messy data, exploring summary insights, generating interactive Plotly charts, and running safe natural-language style queries.

## Features

- Upload `CSV`, `XLSX`, and `JSON` files up to the configured size limit
- Normalize messy data by cleaning headers, coercing types, and dropping empty rows or columns
- Inspect column types, missing values, summary statistics, and a preview table
- Build interactive Plotly charts with dynamic x/y/chart selections
- Run rule-based queries like:
  - `sales trend over time`
  - `top 10 products by revenue`
  - `average salary by department`
  - `2018 to 2025 sales record and which product sold the most`
- Toggle between `Light`, `Dark`, and `System` themes
- Keep secrets in `.env` rather than hardcoding them into the codebase

## Setup

1. Create and activate a virtual environment.
2. Install dependencies with `pip install -r requirements.txt`.
3. Copy `.env.example` to `.env` and update values as needed.
4. Run `python app.py`.
5. Open `http://127.0.0.1:5000`.

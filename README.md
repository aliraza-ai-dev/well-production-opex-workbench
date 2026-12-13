# Oil & Gas Well Production & OpEx Workbench

Interactive Streamlit analytics workbench for auditing multi-source upstream well production logs, downtime events, decline behavior, and unit operating expenditure (OpEx).

## Key Features
- **Multi-Source Ingestion & Data Audit:** Combines well master attributes, daily production/downtime records, and operational scenario parameters with automated quality checks.
- **Production & Cost Analytics:** Tracks oil/gas output, uptime/downtime rates, rolling production trends, anomaly Z-scores, and unit OpEx (`$/bbl`).
- **Scenario Stress Testing:** Evaluates baseline operations against artificial-lift, downtime, and cost shock scenarios.
- **Structured 4-Tab Workbench:** Includes **Overview**, **Visual Analytics**, **Tables & Audit**, and **Source Code** views.

## Project Structure
```text
├── app.py                # Main Streamlit dashboard application
├── requirements.txt      # Python dependencies
└── src/
    ├── __init__.py
    ├── analytics.py      # KPI, rolling window, Z-score & scenario calculations
    └── data_gen.py       # Synthetic multi-source well & production dataset generator

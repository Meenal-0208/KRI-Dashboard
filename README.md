# KRI Analysis Dashboard

A Streamlit dashboard for monitoring Key Risk Indicators (KRIs) across
departments — with risk distribution views, trend analysis, and threshold
breach detection.

## Features
- **CSV upload** — upload any KRI dataset (or use built-in sample data)
- **Risk distribution** — bar chart, pie chart, and stacked risk-by-department view
- **KRI trend analysis** — single-KRI trend line with threshold overlay (daily/weekly/monthly aggregation), plus multi-KRI comparison chart
- **Department filter** — filter by department, KRI, date range, and risk level from the sidebar
- **Threshold breach view** — breach banner, breaches by KRI, breaches by department, breach frequency over time, and a downloadable breach detail table
- **Clean UI** — KPI cards, tabbed layout, custom styling, department heatmap
- **Data export** — download filtered data or breach records as CSV

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Run the app:
   ```bash
   streamlit run app.py
   ```

3. Open the URL shown in your terminal (usually `http://localhost:8501`).

## Using the Dashboard

- Upload a CSV file from the sidebar, **or** check "Use sample demo data" to explore
  the dashboard immediately with generated data (90 days of KRI history across
  6 departments).
- Use the sidebar filters (Department, KRI, Date Range, Risk Level) to narrow
  down the dataset.
- Explore each tab: Risk Distribution, KRI Trend Analysis, Threshold Breach View,
  Department Analysis, and Raw Data.
- Download filtered data or breach-only records as CSV.

## Expected CSV Columns

Column names are matched flexibly (case-insensitive, common aliases supported).

| Field       | Type    | Notes                                                              |
|-------------|---------|----------------------------------------------------------------------|
| Date        | date    | Date of KRI measurement (YYYY-MM-DD recommended)                     |
| Department  | string  | Business unit / department name                                      |
| KRI_Name    | string  | Name of the risk indicator being tracked                              |
| Value       | numeric | The measured KRI value                                                |
| Threshold   | numeric | The risk threshold/limit for that KRI                                 |
| Risk_Level  | string  | Optional: Low / Medium / High / Critical (auto-derived if missing)    |

If a column is missing, the corresponding chart section will show a friendly
notice instead of failing.

## Risk Level Derivation (when not supplied)

Risk level is derived from the ratio of `Value` to `Threshold`:

| Ratio (Value / Threshold) | Risk Level |
|----------------------------|------------|
| < 0.7                      | Low        |
| 0.7 – 0.9                  | Medium     |
| 0.9 – 1.0                  | High       |
| > 1.0 (breach)             | Critical   |

A record is flagged as a **threshold breach** whenever `Value > Threshold`.

## Tech Stack
- [Streamlit](https://streamlit.io/) — web app framework
- [Pandas](https://pandas.pydata.org/) — data manipulation
- [Plotly](https://plotly.com/python/) — interactive charts
- [NumPy](https://numpy.org/) — sample data generation

## Notes
- This dashboard is intended for risk analytics/reporting purposes and should
  be paired with your organization's formal risk management framework and
  governance processes.
- Ensure any data used complies with applicable internal data handling and
  confidentiality policies.

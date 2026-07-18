# KRI Analysis Dashboard

A Streamlit dashboard for monitoring Key Risk Indicators (KRIs) across
departments — with risk distribution views, trend analysis, and threshold
breach detection.
## 🌐 Live Demo
**Try the live application here:**
https://kri-dashboard-whram4cxdrbnhrcehpv8tu.streamlit.app/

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
<img width="1920" height="1080" alt="Screenshot (110)" src="https://github.com/user-attachments/assets/ff4f3ed8-3a56-4c30-a53d-50260ccb5b58" />
<img width="1920" height="1080" alt="Screenshot (111)" src="https://github.com/user-attachments/assets/ea36bab3-6ed2-4709-bffb-e9c08db4e58e" />
<img width="1920" height="1080" alt="Screenshot (112)" src="https://github.com/user-attachments/assets/f5a82efa-eee4-4d7e-b38a-584896598b50" />
<img width="1920" height="1080" alt="Screenshot (113)" src="https://github.com/user-attachments/assets/2284ee04-1a91-4717-bce9-d3a2c37e4976" />

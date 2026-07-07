"""
Key Risk Indicator (KRI) Analysis Dashboard
============================================
A Streamlit application for uploading, monitoring, and analyzing
Key Risk Indicators (KRIs) across departments — with threshold breach
detection and trend analysis.

Run with:
    streamlit run app.py

Expected CSV columns (case-insensitive, flexible naming supported):
    - Date            (date of KRI measurement)
    - Department       (business unit / department name)
    - KRI_Name         (name of the risk indicator, e.g. "Failed Transactions %")
    - Value            (numeric, the measured KRI value)
    - Threshold        (numeric, the risk threshold / limit for that KRI)
    - Risk_Level       (optional: Low / Medium / High / Critical — auto-derived if missing)

The app is tolerant of missing columns and will skip sections it cannot
render, showing a helpful message instead of crashing.
"""

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# --------------------------------------------------------------------------
# Page Configuration
# --------------------------------------------------------------------------
st.set_page_config(
    page_title="KRI Analysis Dashboard",
    page_icon="⚠️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --------------------------------------------------------------------------
# Styling
# --------------------------------------------------------------------------
st.markdown(
    """
    <style>
    .main-header {
        font-size: 2.4rem;
        font-weight: 700;
        color: #7c2d12;
        padding-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 1rem;
        color: #6b7280;
        padding-bottom: 1rem;
    }
    div[data-testid="stMetric"] {
        background-color: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 10px;
        padding: 15px 10px;
    }
    div[data-testid="stMetricLabel"] {
        font-weight: 600;
    }
    .breach-banner {
        background-color: #fef2f2;
        border-left: 5px solid #dc2626;
        padding: 10px 15px;
        border-radius: 6px;
        margin-bottom: 10px;
        color: #7f1d1d;
        font-weight: 500;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# --------------------------------------------------------------------------
# Helper Functions
# --------------------------------------------------------------------------

COLUMN_ALIASES = {
    "date": ["date", "measurement_date", "period", "reporting_date"],
    "department": ["department", "dept", "business_unit", "unit", "division"],
    "kri_name": ["kri_name", "kri", "indicator", "kri_indicator", "metric"],
    "value": ["value", "kri_value", "actual", "measured_value"],
    "threshold": ["threshold", "limit", "kri_threshold", "target_threshold"],
    "risk_level": ["risk_level", "risk_rating", "risk_category", "rag_status"],
}


def find_column(df: pd.DataFrame, key: str):
    """Find the actual column name in df matching a known alias set."""
    candidates = COLUMN_ALIASES.get(key, [key])
    lower_map = {c.lower().strip(): c for c in df.columns}
    for cand in candidates:
        if cand in lower_map:
            return lower_map[cand]
    return None


@st.cache_data
def load_data(uploaded_file):
    df = pd.read_csv(uploaded_file)
    df.columns = [c.strip() for c in df.columns]
    return df


def derive_risk_level(value, threshold):
    """Classify risk level based on how far the value is from its threshold."""
    if pd.isna(value) or pd.isna(threshold) or threshold == 0:
        return "Unknown"
    ratio = value / threshold
    if ratio < 0.7:
        return "Low"
    elif ratio < 0.9:
        return "Medium"
    elif ratio <= 1.0:
        return "High"
    else:
        return "Critical"


RISK_COLOR_MAP = {
    "Low": "#22c55e",
    "Medium": "#eab308",
    "High": "#f97316",
    "Critical": "#dc2626",
    "Unknown": "#9ca3af",
}

RISK_ORDER = ["Low", "Medium", "High", "Critical", "Unknown"]


# --------------------------------------------------------------------------
# Sidebar - Upload & Sample Data
# --------------------------------------------------------------------------
st.sidebar.title("⚠️ Dashboard Controls")
st.sidebar.markdown("Upload your KRI dataset (CSV format) to begin.")

uploaded_file = st.sidebar.file_uploader("Upload KRI Data (CSV)", type=["csv"])
sample_toggle = st.sidebar.checkbox("Use sample demo data instead", value=False)


def generate_sample_data():
    rng = np.random.default_rng(7)
    departments = ["Finance", "Operations", "IT & Security", "Compliance", "HR", "Treasury"]
    kri_catalog = {
        "Failed Transactions %": (2.0, 5.0),
        "System Downtime (hrs)": (1.0, 4.0),
        "Customer Complaints (count)": (20, 60),
        "Overdue Compliance Tasks": (3, 10),
        "Employee Turnover %": (5.0, 15.0),
        "Fraud Incidents (count)": (0, 5),
        "Liquidity Ratio Deviation %": (2.0, 8.0),
        "Late Regulatory Filings": (0, 3),
    }

    dates = pd.date_range(end=pd.Timestamp.today().normalize(), periods=90, freq="D")

    rows = []
    for dept in departments:
        # each department tracks a subset of KRIs
        dept_kris = rng.choice(list(kri_catalog.keys()), size=4, replace=False)
        for kri in dept_kris:
            base, threshold = kri_catalog[kri]
            trend_drift = rng.normal(0, 0.02)
            values = []
            current = base
            for _ in dates:
                current = max(0, current + rng.normal(trend_drift, base * 0.08 + 0.05))
                values.append(current)
            for d, v in zip(dates, values):
                rows.append({
                    "Date": d,
                    "Department": dept,
                    "KRI_Name": kri,
                    "Value": round(v, 2),
                    "Threshold": threshold,
                })

    df = pd.DataFrame(rows)
    df["Risk_Level"] = df.apply(lambda r: derive_risk_level(r["Value"], r["Threshold"]), axis=1)
    return df


df = None
if sample_toggle:
    df = generate_sample_data()
elif uploaded_file is not None:
    try:
        df = load_data(uploaded_file)
    except Exception as e:
        st.sidebar.error(f"Could not read file: {e}")

# --------------------------------------------------------------------------
# Main Header
# --------------------------------------------------------------------------
st.markdown('<div class="main-header">⚠️ KRI Analysis Dashboard</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="sub-header">Upload Key Risk Indicator data to monitor risk levels, '
    'track trends over time, and detect threshold breaches across departments.</div>',
    unsafe_allow_html=True,
)

if df is None:
    st.info(
        "👈 Upload a CSV file from the sidebar, or check **'Use sample demo data'** "
        "to explore the dashboard with generated data."
    )
    with st.expander("📋 Expected CSV Format / Column Guide"):
        st.write(
            "The dashboard looks for these columns (names are flexible / case-insensitive):"
        )
        st.table(pd.DataFrame({
            "Field": ["Date", "Department", "KRI_Name", "Value", "Threshold", "Risk_Level"],
            "Notes": [
                "Date of KRI measurement (YYYY-MM-DD recommended)",
                "Business unit / department name",
                "Name of the risk indicator being tracked",
                "Numeric — the measured KRI value",
                "Numeric — the risk threshold/limit for that KRI",
                "Optional: Low / Medium / High / Critical (auto-derived if missing)",
            ],
        }))
    st.stop()

# --------------------------------------------------------------------------
# Column Detection & Preparation
# --------------------------------------------------------------------------
col_date = find_column(df, "date")
col_dept = find_column(df, "department")
col_kri = find_column(df, "kri_name")
col_value = find_column(df, "value")
col_threshold = find_column(df, "threshold")
col_risk = find_column(df, "risk_level")

if col_date:
    df[col_date] = pd.to_datetime(df[col_date], errors="coerce")

if col_risk is None and col_value and col_threshold:
    df["Risk_Level"] = df.apply(lambda r: derive_risk_level(r[col_value], r[col_threshold]), axis=1)
    col_risk = "Risk_Level"

if col_value and col_threshold:
    df["Breach"] = df[col_value] > df[col_threshold]
else:
    df["Breach"] = False

# --------------------------------------------------------------------------
# Sidebar Filters
# --------------------------------------------------------------------------
st.sidebar.markdown("---")
st.sidebar.subheader("🔍 Filters")

filtered_df = df.copy()

if col_dept:
    dept_options = sorted(df[col_dept].dropna().unique().tolist())
    selected_depts = st.sidebar.multiselect("Department", dept_options, default=dept_options)
    filtered_df = filtered_df[filtered_df[col_dept].isin(selected_depts)]

if col_kri:
    kri_options = sorted(df[col_kri].dropna().unique().tolist())
    selected_kris = st.sidebar.multiselect("KRI", kri_options, default=kri_options)
    filtered_df = filtered_df[filtered_df[col_kri].isin(selected_kris)]

if col_date and filtered_df[col_date].notna().any():
    min_date = filtered_df[col_date].min().date()
    max_date = filtered_df[col_date].max().date()
    if min_date < max_date:
        date_range = st.sidebar.date_input("Date Range", (min_date, max_date), min_value=min_date, max_value=max_date)
        if isinstance(date_range, tuple) and len(date_range) == 2:
            filtered_df = filtered_df[
                (filtered_df[col_date].dt.date >= date_range[0]) &
                (filtered_df[col_date].dt.date <= date_range[1])
            ]

if col_risk:
    risk_options = [r for r in RISK_ORDER if r in df[col_risk].unique()]
    selected_risks = st.sidebar.multiselect("Risk Level", risk_options, default=risk_options)
    filtered_df = filtered_df[filtered_df[col_risk].isin(selected_risks)]

st.sidebar.markdown("---")
st.sidebar.caption(f"Showing **{len(filtered_df):,}** of **{len(df):,}** KRI records.")

if filtered_df.empty:
    st.warning("No records match the current filters. Adjust filters in the sidebar.")
    st.stop()

# --------------------------------------------------------------------------
# Threshold Breach Banner
# --------------------------------------------------------------------------
breach_count = int(filtered_df["Breach"].sum())
if breach_count > 0:
    st.markdown(
        f'<div class="breach-banner">🚨 {breach_count} threshold breach(es) detected '
        f'in the current filtered view.</div>',
        unsafe_allow_html=True,
    )

# --------------------------------------------------------------------------
# KPI Cards
# --------------------------------------------------------------------------
st.markdown("### 📊 Key Performance Indicators")

kpi_cols = st.columns(5)

total_records = len(filtered_df)
total_kris = filtered_df[col_kri].nunique() if col_kri else np.nan
total_depts = filtered_df[col_dept].nunique() if col_dept else np.nan
breach_rate = filtered_df["Breach"].mean() * 100 if "Breach" in filtered_df else np.nan
critical_count = (filtered_df[col_risk] == "Critical").sum() if col_risk else 0

with kpi_cols[0]:
    st.metric("Total Records", f"{total_records:,}")

with kpi_cols[1]:
    st.metric("Tracked KRIs", f"{total_kris:,}" if not pd.isna(total_kris) else "N/A")

with kpi_cols[2]:
    st.metric("Departments", f"{total_depts:,}" if not pd.isna(total_depts) else "N/A")

with kpi_cols[3]:
    st.metric("Threshold Breach Rate", f"{breach_rate:.1f}%" if not pd.isna(breach_rate) else "N/A")

with kpi_cols[4]:
    st.metric("Critical Risk Count", f"{critical_count:,}")

st.markdown("---")

# --------------------------------------------------------------------------
# Tabs for organized sections
# --------------------------------------------------------------------------
tab_risk, tab_trend, tab_breach, tab_dept, tab_data = st.tabs(
    ["🎯 Risk Distribution", "📈 KRI Trend Analysis", "🚨 Threshold Breach View",
     "🏢 Department Analysis", "📄 Raw Data"]
)

# --- Risk Distribution -----------------------------------------------------
with tab_risk:
    if col_risk:
        c1, c2 = st.columns(2)
        with c1:
            risk_counts = filtered_df[col_risk].value_counts().reindex(
                [r for r in RISK_ORDER if r in filtered_df[col_risk].unique()]
            ).fillna(0)
            fig = px.bar(
                x=risk_counts.index, y=risk_counts.values,
                title="Risk Level Distribution",
                labels={"x": "Risk Level", "y": "Count"},
                color=risk_counts.index,
                color_discrete_map=RISK_COLOR_MAP,
            )
            st.plotly_chart(fig, use_container_width=True)

        with c2:
            fig2 = px.pie(
                names=risk_counts.index, values=risk_counts.values,
                title="Risk Level Share (%)", hole=0.4,
                color=risk_counts.index,
                color_discrete_map=RISK_COLOR_MAP,
            )
            st.plotly_chart(fig2, use_container_width=True)

        if col_dept:
            cross = pd.crosstab(filtered_df[col_dept], filtered_df[col_risk])
            cross = cross[[c for c in RISK_ORDER if c in cross.columns]]
            fig3 = px.bar(
                cross, barmode="stack",
                title="Risk Level by Department",
                color_discrete_map=RISK_COLOR_MAP,
            )
            fig3.update_layout(xaxis_title="Department", yaxis_title="Count")
            st.plotly_chart(fig3, use_container_width=True)
    else:
        st.warning("No 'Risk_Level' column detected, and it could not be derived "
                    "(requires both 'Value' and 'Threshold' columns).")

# --- KRI Trend Analysis -----------------------------------------------------
with tab_trend:
    if col_date and col_value and col_kri:
        c1, c2 = st.columns([2, 1])
        with c2:
            trend_kri_options = sorted(filtered_df[col_kri].dropna().unique().tolist())
            selected_trend_kri = st.selectbox("Select KRI to Trend", trend_kri_options)
            agg_option = st.radio("Aggregation", ["Daily (raw)", "Weekly Avg", "Monthly Avg"], index=1)

        with c1:
            trend_df = filtered_df[filtered_df[col_kri] == selected_trend_kri].copy()
            trend_df = trend_df.sort_values(col_date)

            if agg_option == "Weekly Avg":
                trend_df = trend_df.set_index(col_date).resample("W")[col_value].mean().reset_index()
            elif agg_option == "Monthly Avg":
                trend_df = trend_df.set_index(col_date).resample("ME")[col_value].mean().reset_index()

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=trend_df[col_date], y=trend_df[col_value],
                mode="lines+markers", name=selected_trend_kri,
                line=dict(color="#2563eb", width=2),
            ))

            if col_threshold:
                thresh_val = filtered_df[filtered_df[col_kri] == selected_trend_kri][col_threshold].iloc[0]
                fig.add_hline(
                    y=thresh_val, line_dash="dash", line_color="#dc2626",
                    annotation_text="Threshold", annotation_position="top left",
                )

            fig.update_layout(
                title=f"Trend: {selected_trend_kri}",
                xaxis_title="Date", yaxis_title="Value",
            )
            st.plotly_chart(fig, use_container_width=True)

        # Multi-KRI comparison
        st.markdown("#### Compare Multiple KRIs Over Time")
        compare_kris = st.multiselect(
            "Select KRIs to compare", trend_kri_options,
            default=trend_kri_options[: min(3, len(trend_kri_options))],
        )
        if compare_kris:
            compare_df = filtered_df[filtered_df[col_kri].isin(compare_kris)].copy()
            compare_df = compare_df.sort_values(col_date)
            fig4 = px.line(
                compare_df, x=col_date, y=col_value, color=col_kri,
                title="Multi-KRI Trend Comparison",
            )
            st.plotly_chart(fig4, use_container_width=True)
    else:
        st.warning("Trend analysis requires 'Date', 'KRI_Name', and 'Value' columns.")

# --- Threshold Breach View -----------------------------------------------
with tab_breach:
    if col_value and col_threshold:
        breach_df = filtered_df[filtered_df["Breach"]].copy()

        if breach_df.empty:
            st.success("✅ No threshold breaches found in the current filtered view.")
        else:
            st.markdown(f"**{len(breach_df)} breach record(s) found.**")

            c1, c2 = st.columns(2)
            with c1:
                if col_kri:
                    breach_by_kri = breach_df[col_kri].value_counts().reset_index()
                    breach_by_kri.columns = ["KRI", "Breach Count"]
                    fig = px.bar(
                        breach_by_kri, x="Breach Count", y="KRI", orientation="h",
                        title="Breaches by KRI", color="Breach Count",
                        color_continuous_scale="Reds",
                    )
                    fig.update_layout(yaxis=dict(categoryorder="total ascending"))
                    st.plotly_chart(fig, use_container_width=True)

            with c2:
                if col_dept:
                    breach_by_dept = breach_df[col_dept].value_counts().reset_index()
                    breach_by_dept.columns = ["Department", "Breach Count"]
                    fig2 = px.bar(
                        breach_by_dept, x="Department", y="Breach Count",
                        title="Breaches by Department", color="Breach Count",
                        color_continuous_scale="Reds",
                    )
                    st.plotly_chart(fig2, use_container_width=True)

            if col_date:
                breach_over_time = breach_df.set_index(col_date).resample("W").size().reset_index(name="Breaches")
                fig3 = px.area(
                    breach_over_time, x=col_date, y="Breaches",
                    title="Breach Frequency Over Time (Weekly)",
                    color_discrete_sequence=["#dc2626"],
                )
                st.plotly_chart(fig3, use_container_width=True)

            st.markdown("#### Breach Detail Table")
            display_cols = [c for c in [col_date, col_dept, col_kri, col_value, col_threshold, col_risk] if c]
            breach_display = breach_df[display_cols].sort_values(
                col_date if col_date else display_cols[0], ascending=False
            )
            st.dataframe(breach_display, use_container_width=True, hide_index=True)

            csv_bytes = breach_display.to_csv(index=False).encode("utf-8")
            st.download_button(
                "⬇️ Download Breach Records as CSV",
                data=csv_bytes, file_name="kri_threshold_breaches.csv", mime="text/csv",
            )
    else:
        st.warning("Threshold breach detection requires both 'Value' and 'Threshold' columns.")

# --- Department Analysis -----------------------------------------------
with tab_dept:
    if col_dept:
        c1, c2 = st.columns(2)
        with c1:
            dept_counts = filtered_df[col_dept].value_counts().reset_index()
            dept_counts.columns = ["Department", "Count"]
            fig = px.pie(
                dept_counts, names="Department", values="Count",
                title="Record Share by Department", hole=0.4,
            )
            st.plotly_chart(fig, use_container_width=True)

        with c2:
            if col_value and col_threshold:
                dept_summary = filtered_df.groupby(col_dept).agg(
                    Avg_Value=(col_value, "mean"),
                    Avg_Threshold=(col_threshold, "mean"),
                    Breach_Count=("Breach", "sum"),
                    Record_Count=(col_value, "count"),
                ).round(2).reset_index()
                fig2 = px.bar(
                    dept_summary, x=col_dept, y="Breach_Count",
                    title="Breach Count by Department", color="Breach_Count",
                    color_continuous_scale="OrRd",
                )
                st.plotly_chart(fig2, use_container_width=True)

        if col_value and col_threshold and col_kri:
            st.markdown("#### Department Summary Table")
            st.dataframe(dept_summary, use_container_width=True, hide_index=True)

        if col_kri and col_value:
            st.markdown("#### Average KRI Value Heatmap by Department")
            pivot = filtered_df.pivot_table(index=col_dept, columns=col_kri, values=col_value, aggfunc="mean")
            fig3 = px.imshow(
                pivot, text_auto=".1f", aspect="auto",
                color_continuous_scale="YlOrRd",
                title="Average KRI Value by Department",
            )
            st.plotly_chart(fig3, use_container_width=True)
    else:
        st.warning("No 'Department' column detected in the dataset.")

# --- Raw Data ---------------------------------------------------------
with tab_data:
    st.dataframe(filtered_df, use_container_width=True)
    csv_bytes = filtered_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇️ Download Filtered Data as CSV",
        data=csv_bytes,
        file_name="filtered_kri_data.csv",
        mime="text/csv",
    )

st.markdown("---")
st.caption("KRI Analysis Dashboard · Built with Streamlit & Plotly")

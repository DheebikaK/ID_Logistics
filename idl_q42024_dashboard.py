
# ID Logistics Q4 2024 – Streamlit Dashboard
# -------------------------------------------------
# How to run locally:
#   1) pip install streamlit pandas altair python-dateutil
#   2) streamlit run idl_q42024_dashboard.py
#
# Data Source: User-provided press release PDF for ID Logistics Q4 2024.
# This app uses a structured extract of the figures in that document.
# -------------------------------------------------

import streamlit as st
import pandas as pd
import altair as alt
from datetime import datetime

st.set_page_config(page_title="ID Logistics – Q4 2024 Dashboard", layout="wide")

# ---------- Raw structured data (from the press release) ----------
# Quarterly breakdown (Q4 2024 vs Q4 2023)
q4_data = [
    {"Region": "France", "Q4_2024_€m": 240.5, "Q4_2023_€m": 209.1, "YoY_%": 15.0, "LFL_%": 15.0},
    {"Region": "Europe (ex-France)", "Q4_2024_€m": 448.6, "Q4_2023_€m": 386.8, "YoY_%": 16.0, "LFL_%": 14.8},
    {"Region": "North America", "Q4_2024_€m": 163.7, "Q4_2023_€m": 117.4, "YoY_%": 39.4, "LFL_%": 38.4},
    {"Region": "Other (LatAm & Asia)", "Q4_2024_€m": 72.3, "Q4_2023_€m": 62.9, "YoY_%": 14.9, "LFL_%": 26.6}
]
q4_df = pd.DataFrame(q4_data)

# Totals
q4_totals = {"Total_Q4_2024_€m": 925.1, "Total_Q4_2023_€m": 776.2, "YoY_%": 19.2, "LFL_%": 19.4}

# Full year breakdown (FY 2024 vs FY 2023)
fy_data = [
    {"Region": "France", "FY_2024_€m": 868.1, "FY_2023_€m": 826.5, "YoY_%": 5.0, "LFL_%": 5.0},
    {"Region": "Europe (ex-France)", "FY_2024_€m": 1_575.8, "FY_2023_€m": 1_287.2, "YoY_%": 22.4, "LFL_%": 16.8},
    {"Region": "North America", "FY_2024_€m": 554.2, "FY_2023_€m": 398.0, "YoY_%": 39.2, "LFL_%": 39.3},
    {"Region": "Other (LatAm & Asia)", "FY_2024_€m": 272.9, "FY_2023_€m": 235.7, "YoY_%": 15.8, "LFL_%": 24.9}
]
fy_df = pd.DataFrame(fy_data)

fy_totals = {"Total_FY_2024_€m": 3_271.0, "Total_FY_2023_€m": 2_747.4, "YoY_%": 19.1, "LFL_%": 17.2}

# ---------- Sidebar ----------
st.sidebar.header("Filters")
view = st.sidebar.radio("View", ["Quarter (Q4 2024)", "Full Year (FY 2024)"])
show_lfl = st.sidebar.checkbox("Show like-for-like growth (LFL %)", value=True)

st.sidebar.caption("Note: LFL adjusts for scope changes and FX to show organic performance.")
st.sidebar.markdown("---")
st.sidebar.markdown(
    "**Source:** ID Logistics press release (Jan 27, 2025)."
)

# ---------- Header ----------
st.title("ID Logistics – Performance Dashboard")
st.caption("Revenues by region with YoY and like-for-like (LFL) growth.")

# ---------- KPI cards ----------
def kpi_card(label, value, help_text=None):
    st.metric(label, value, help=help_text)

if view == "Quarter (Q4 2024)":
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        kpi_card("Q4 2024 Revenue (€m)", f"{q4_totals['Total_Q4_2024_€m']:,}")
    with col2:
        kpi_card("Q4 2023 Revenue (€m)", f"{q4_totals['Total_Q4_2023_€m']:,}")
    with col3:
        kpi_card("YoY Growth", f"{q4_totals['YoY_%']:.1f}%")
    with col4:
        kpi_card("LFL Growth", f"{q4_totals['LFL_%']:.1f}%", help_text="Like-for-like basis")

else:
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        kpi_card("FY 2024 Revenue (€m)", f"{fy_totals['Total_FY_2024_€m']:,}")
    with col2:
        kpi_card("FY 2023 Revenue (€m)", f"{fy_totals['Total_FY_2023_€m']:,}")
    with col3:
        kpi_card("YoY Growth", f"{fy_totals['YoY_%']:.1f}%")
    with col4:
        kpi_card("LFL Growth", f"{fy_totals['LFL_%']:.1f}%", help_text="Like-for-like basis")

st.markdown("---")

# ---------- Tables & Charts ----------
if view == "Quarter (Q4 2024)":
    st.subheader("Q4 2024: Revenues by Region (€m)")
    q4_table = q4_df.copy()
    q4_table["Δ €m"] = (q4_table["Q4_2024_€m"] - q4_table["Q4_2023_€m"]).round(1)
    st.dataframe(q4_table, use_container_width=True)

    # Stacked chart – 2023 vs 2024 by region
    q4_chart_df = q4_df.melt(id_vars=["Region"], value_vars=["Q4_2023_€m", "Q4_2024_€m"],
                              var_name="Period", value_name="€m")
    chart = (
        alt.Chart(q4_chart_df)
        .mark_bar()
        .encode(
            x=alt.X("Region:N", sort="-y", title=None),
            y=alt.Y("€m:Q"),
            color=alt.Color("Period:N"),
            tooltip=["Region", "Period", "€m"]
        )
        .properties(height=360)
    )
    st.altair_chart(chart, use_container_width=True)

    # Growth chart
    growth_cols = ["YoY_%"] + (["LFL_%"] if show_lfl else [])
    growth_df = q4_df[["Region"] + growth_cols].melt("Region", var_name="Metric", value_name="Growth_%")
    growth_chart = (
        alt.Chart(growth_df)
        .mark_point(size=120)
        .encode(
            x=alt.X("Region:N", title=None, sort="-y"),
            y=alt.Y("Growth_%:Q"),
            color="Metric:N",
            tooltip=["Region", "Metric", alt.Tooltip("Growth_%:Q", format=".1f")]
        )
        .properties(height=300)
    )
    st.altair_chart(growth_chart, use_container_width=True)

else:
    st.subheader("FY 2024: Revenues by Region (€m)")
    fy_table = fy_df.copy()
    fy_table["Δ €m"] = (fy_table["FY_2024_€m"] - fy_table["FY_2023_€m"]).round(1)
    st.dataframe(fy_table, use_container_width=True)

    # 2023 vs 2024 by region
    fy_chart_df = fy_df.melt(id_vars=["Region"], value_vars=["FY_2023_€m", "FY_2024_€m"],
                              var_name="Period", value_name="€m")
    fy_chart = (
        alt.Chart(fy_chart_df)
        .mark_bar()
        .encode(
            x=alt.X("Region:N", sort="-y", title=None),
            y=alt.Y("€m:Q"),
            color=alt.Color("Period:N"),
            tooltip=["Region", "Period", "€m"]
        )
        .properties(height=360)
    )
    st.altair_chart(fy_chart, use_container_width=True)

    # Growth chart
    growth_cols = ["YoY_%"] + (["LFL_%"] if show_lfl else [])
    growth_df = fy_df[["Region"] + growth_cols].melt("Region", var_name="Metric", value_name="Growth_%")
    growth_chart = (
        alt.Chart(growth_df)
        .mark_point(size=120)
        .encode(
            x=alt.X("Region:N", title=None, sort="-y"),
            y=alt.Y("Growth_%:Q"),
            color="Metric:N",
            tooltip=["Region", "Metric", alt.Tooltip("Growth_%:Q", format=".1f")]
        )
        .properties(height=300)
    )
    st.altair_chart(growth_chart, use_container_width=True)

st.markdown("---")

# ---------- Downloads ----------
st.subheader("Download Data")
q4_csv = q4_df.to_csv(index=False).encode("utf-8")
fy_csv = fy_df.to_csv(index=False).encode("utf-8")
col_a, col_b = st.columns(2)
with col_a:
    st.download_button("Download Q4 by Region (CSV)", q4_csv, file_name="idlogistics_q4_2024.csv", mime="text/csv")
with col_b:
    st.download_button("Download FY by Region (CSV)", fy_csv, file_name="idlogistics_fy_2024.csv", mime="text/csv")

# ---------- Notes ----------
with st.expander("Notes & Definitions"):
    st.markdown('''
**YoY %** compares 2024 with 2023 as reported.  
**LFL %** (Like-for-like) adjusts for scope changes and FX to show organic growth.  
Figures reflect the press release numbers and may be rounded.
''')

st.caption("Built with Streamlit • Last updated: " + datetime.now().strftime("%Y-%m-%d %H:%M"))

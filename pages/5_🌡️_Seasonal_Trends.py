"""
Page 5 — Seasonal & Trend Analysis
"""
import streamlit as st
import plotly.express as px
import pandas as pd
from utils.data_loader import load_data, get_cities
from utils.charts import bar_seasonal
from utils.theme import apply_theme, render_sidebar_brand, render_page_banner, style_plotly

st.set_page_config(page_title="Seasonal Trends · BreathAnalytics", page_icon="🌡️", layout="wide")
apply_theme()

df = load_data()
cities = get_cities(df)

with st.sidebar:
    render_sidebar_brand("Seasonal Trends")
    sel_cities = st.multiselect("Filter by Cities (optional)", cities)
    seasons = st.multiselect(
        "Seasons",
        ["Winter", "Summer", "Monsoon", "Post-Monsoon"],
        default=["Winter", "Summer", "Monsoon", "Post-Monsoon"],
    )

render_page_banner(
    "🌡️ Seasonal & Multi-Year Trends",
    "Analyze how Monsoon relief, Post-Monsoon stubble/festive spikes, and Winter inversions drive India's AQI cycle.",
    badge="Temporal Patterns",
)

filt = df.copy()
if sel_cities:
    filt = filt[filt["City"].isin(sel_cities)]
if seasons:
    filt = filt[filt["Season"].isin(seasons)]

if filt.empty:
    st.warning("No data matches the selected filters.")
    st.stop()

# ── Seasonal bar ──────────────────────────────────────────────────────────────
st.plotly_chart(bar_seasonal(filt, sel_cities or None), use_container_width=True)

st.markdown("---")

# ── Monthly average across all years ─────────────────────────────────────────
st.subheader("📆 Month-wise Average AQI (All Years)")
month_order = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
monthly = filt.groupby("Month_Name")["AQI"].mean().reindex(month_order).reset_index()
monthly.columns = ["Month", "Avg AQI"]
fig_m = px.line(
    monthly,
    x="Month",
    y="Avg AQI",
    markers=True,
    template="plotly_dark",
    color_discrete_sequence=["#34d399"],
    title="Average AQI by Month",
)
fig_m.update_traces(line_width=2.5, marker_size=8, fill="tozeroy", fillcolor="rgba(52, 211, 153, 0.10)")
st.plotly_chart(style_plotly(fig_m), use_container_width=True)

st.markdown("---")

# ── Year-on-year trend ────────────────────────────────────────────────────────
st.subheader("📈 Year-on-Year AQI Change")
yearly = filt.groupby("Year")["AQI"].mean().reset_index()
yearly.columns = ["Year", "Avg AQI"]
yearly["Change"] = yearly["Avg AQI"].diff()
yearly["Direction"] = yearly["Change"].apply(
    lambda x: "⬇️ Improved" if x < 0 else ("⬆️ Worsened" if x > 0 else "➡️ Baseline")
)

fig_y = px.bar(
    yearly,
    x="Year",
    y="Avg AQI",
    template="plotly_dark",
    color="Avg AQI",
    color_continuous_scale=[[0, "#00b050"], [0.5, "#ff9900"], [1, "#ef4444"]],
    title="Average AQI per Year",
)
fig_y.update_layout(coloraxis_showscale=False)
st.plotly_chart(style_plotly(fig_y), use_container_width=True)

st.dataframe(yearly.set_index("Year").round(2), use_container_width=True)

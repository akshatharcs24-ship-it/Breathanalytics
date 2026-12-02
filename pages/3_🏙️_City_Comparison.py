"""
Page 3 — City Comparison
"""
import streamlit as st
from utils.data_loader import load_data, get_cities
from utils.charts import boxplot_cities, bar_ranked_cities, bar_yearly_comparison
from utils.theme import apply_theme, render_sidebar_brand, render_page_banner

st.set_page_config(page_title="City Comparison · BreathAnalytics", page_icon="🏙️", layout="wide")
apply_theme()

df = load_data()
cities = get_cities(df)

with st.sidebar:
    render_sidebar_brand("City Comparison")
    selected = st.multiselect(
        "Select Cities to Compare (max 5)",
        cities,
        default=["Delhi", "Bengaluru", "Mumbai"] if all(c in cities for c in ["Delhi", "Bengaluru", "Mumbai"]) else cities[:3],
        max_selections=5,
    )
    top_n = st.slider("Top N cities in ranked chart", 5, 26, 15)

render_page_banner(
    "🏙️ City-to-City Comparison",
    "Benchmark AQI spread, median exposure, and annual progression across major Indian urban centres.",
    badge="Multi-City Benchmark",
)

if not selected:
    st.warning("Select at least one city from the sidebar.")
    st.stop()

# ── Ranked bar ────────────────────────────────────────────────────────────────
st.plotly_chart(bar_ranked_cities(df, top_n), use_container_width=True)

st.markdown("---")

# ── Box plot ──────────────────────────────────────────────────────────────────
st.subheader("📦 AQI Distribution (Box Plot)")
st.plotly_chart(boxplot_cities(df, selected), use_container_width=True)

st.markdown("---")

# ── Year-wise comparison ──────────────────────────────────────────────────────
st.subheader("📆 Year-wise Average AQI")
st.plotly_chart(bar_yearly_comparison(df, selected), use_container_width=True)

# ── Comparison table ──────────────────────────────────────────────────────────
st.markdown("---")
st.subheader("📋 Summary Table")
summary = (
    df[df["City"].isin(selected)]
    .groupby("City")["AQI"]
    .agg(["mean", "median", "max", "min", "std"])
    .round(1)
    .rename(columns={"mean": "Avg AQI", "median": "Median", "max": "Max", "min": "Min", "std": "Std Dev"})
    .sort_values("Avg AQI", ascending=False)
)
st.dataframe(summary, use_container_width=True)

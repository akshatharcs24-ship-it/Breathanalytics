"""
Page 6 — Hotspot Finder
"""
import streamlit as st
import plotly.express as px
import pandas as pd
from utils.data_loader import load_data
from utils.charts import heatmap_hotspot
from utils.theme import apply_theme, render_sidebar_brand, render_page_banner, style_plotly

st.set_page_config(page_title="Hotspot Finder · BreathAnalytics", page_icon="🔥", layout="wide")
apply_theme()

df = load_data()

with st.sidebar:
    render_sidebar_brand("Hotspot Finder")
    top_n = st.slider("Top N cities", 5, 26, 15)
    threshold = st.selectbox("Hotspot Threshold", ["Poor", "Very Poor", "Severe"], index=1)

render_page_banner(
    "🔥 Pollution Hotspot Finder",
    "Pinpoint cities and calendar months experiencing the highest concentration of hazardous air quality days.",
    badge=f"Threshold: {threshold}+",
)

# ── City × Month heatmap ──────────────────────────────────────────────────────
st.plotly_chart(heatmap_hotspot(df, top_n), use_container_width=True)

st.markdown("---")

# ── Bad-day counts ────────────────────────────────────────────────────────────
if "AQI_Bucket" in df.columns:
    bad_cats = {
        "Poor": ["Poor", "Very Poor", "Severe"],
        "Very Poor": ["Very Poor", "Severe"],
        "Severe": ["Severe"],
    }[threshold]

    bad = df[df["AQI_Bucket"].isin(bad_cats)]
    counts = bad.groupby("City").size().sort_values(ascending=False).head(top_n).reset_index()
    counts.columns = ["City", f"{threshold}+ Days"]

    col_chart, col_table = st.columns([3, 2])

    with col_chart:
        fig = px.bar(
            counts,
            x=f"{threshold}+ Days",
            y="City",
            orientation="h",
            template="plotly_dark",
            color=f"{threshold}+ Days",
            color_continuous_scale=[[0, "#ff9900"], [1, "#ef4444"]],
            title=f"Cities with Most '{threshold}' or Worse Days",
        )
        fig.update_layout(yaxis=dict(autorange="reversed"), coloraxis_showscale=False)
        st.plotly_chart(style_plotly(fig), use_container_width=True)

    with col_table:
        st.subheader("🏆 Repeat Offenders")
        med = counts[f"{threshold}+ Days"].median() if not counts.empty else 0
        for _, row in counts.iterrows():
            badge = "🔴" if row[f"{threshold}+ Days"] > med else "🟠"
            st.markdown(
                f'<div style="display:flex;justify-content:space-between;align-items:center;padding:10px 14px;'
                f'background:rgba(127,29,29,0.26);border:1px solid rgba(248,113,113,0.24);border-radius:10px;margin:5px 0;">'
                f'<span style="font-weight:600;color:#fee2e2;">{badge} {row["City"]}</span>'
                f'<span style="color:#f87171;font-family:JetBrains Mono,monospace;font-weight:700;">{row[f"{threshold}+ Days"]} days</span></div>',
                unsafe_allow_html=True,
            )
else:
    st.warning("AQI_Bucket column not found in dataset.")

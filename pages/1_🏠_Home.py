"""
Page 1 — Home / Overview
"""
import streamlit as st
import pandas as pd
import plotly.express as px
from utils.data_loader import load_data, AQI_COLORS, CITY_COORDS
from utils.theme import apply_theme, render_sidebar_brand, render_page_banner, style_plotly

st.set_page_config(page_title="Overview · BreathAnalytics", page_icon="🏠", layout="wide")
apply_theme()

with st.sidebar:
    render_sidebar_brand("National Overview")
    year_filter = st.slider("Filter Year Range", 2015, 2026, (2015, 2026))

df_all = load_data()
df = df_all[df_all["Year"].between(*year_filter)]

render_page_banner(
    "🏠 India Air Quality Overview",
    "National snapshot across CPCB monitoring cities, with geo-spatial AQI mapping and best/worst city rankings.",
    badge=f"Years {year_filter[0]}–{year_filter[1]}",
)

# ── KPI Cards ─────────────────────────────────────────────────────────────────
c1, c2, c3, c4, c5 = st.columns(5)
metrics = [
    (c1, "🏙️", len(df["City"].unique()), "Cities Covered"),
    (c2, "📅", f"{df['Year'].min()}–{df['Year'].max()}", "Year Range"),
    (c3, "📊", f"{len(df):,}", "Total Records"),
    (c4, "🌫️", f"{df['AQI'].mean():.0f}", "Overall Avg AQI"),
    (c5, "🔬", "12", "Pollutants Tracked"),
]
for col, icon, val, label in metrics:
    with col:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-icon">{icon}</div>
                <div class="kpi-value">{val}</div>
                <div class="kpi-label">{label}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.markdown("<br>", unsafe_allow_html=True)

# ── AQI Category legend ────────────────────────────────────────────────────────
st.markdown(
    "**AQI Scale:**  "
    + "".join(
        [
            f'<span class="aqi-badge" style="background:{c};color:{"#042f2e" if k in ["Good","Satisfactory","Moderate"] else "#fff"}">{k}</span>'
            for k, c in AQI_COLORS.items()
        ]
    ),
    unsafe_allow_html=True,
)

st.markdown("---")

# ── City AQI bubble map ────────────────────────────────────────────────────────
st.subheader("📍 City-wise Average AQI Map")

city_avg = df.groupby("City")["AQI"].mean().reset_index()
city_avg.columns = ["City", "Avg AQI"]
city_avg["lat"] = city_avg["City"].map(lambda c: CITY_COORDS.get(c, (None, None))[0])
city_avg["lon"] = city_avg["City"].map(lambda c: CITY_COORDS.get(c, (None, None))[1])
city_map_df = city_avg.dropna(subset=["lat", "lon"])

if hasattr(px, "scatter_map"):
    fig_map = px.scatter_map(
        city_map_df,
        lat="lat",
        lon="lon",
        size="Avg AQI",
        color="Avg AQI",
        hover_name="City",
        hover_data={"Avg AQI": ":.1f", "lat": False, "lon": False},
        color_continuous_scale=[[0, "#00b050"], [0.33, "#facc15"], [0.66, "#ff9900"], [1, "#ef4444"]],
        size_max=30,
        zoom=3.9,
        center={"lat": 22.0, "lon": 79.0},
        map_style="carto-darkmatter",
        title=f"Average AQI by City ({year_filter[0]}–{year_filter[1]})",
    )
else:
    fig_map = px.scatter_mapbox(
        city_map_df,
        lat="lat",
        lon="lon",
        size="Avg AQI",
        color="Avg AQI",
        hover_name="City",
        hover_data={"Avg AQI": ":.1f", "lat": False, "lon": False},
        color_continuous_scale=[[0, "#00b050"], [0.33, "#facc15"], [0.66, "#ff9900"], [1, "#ef4444"]],
        size_max=30,
        zoom=3.9,
        center={"lat": 22.0, "lon": 79.0},
        mapbox_style="carto-darkmatter",
        title=f"Average AQI by City ({year_filter[0]}–{year_filter[1]})",
    )
fig_map = style_plotly(fig_map, height=520)
fig_map.update_layout(margin=dict(l=0, r=0, t=48, b=0))
st.plotly_chart(fig_map, use_container_width=True)

# ── Top 5 worst & best cities ─────────────────────────────────────────────────
st.markdown("---")
col_w, col_b = st.columns(2)

with col_w:
    st.markdown("### 🔴 Most Polluted Cities")
    worst = city_avg.nlargest(5, "Avg AQI")[["City", "Avg AQI"]]
    for _, row in worst.iterrows():
        st.markdown(
            f'<div style="display:flex;justify-content:space-between;align-items:center;padding:12px 16px;'
            f'background:rgba(127,29,29,0.28);border:1px solid rgba(248,113,113,0.28);border-radius:12px;margin:6px 0;">'
            f'<span style="font-weight:600;color:#fee2e2;">🏙️ {row["City"]}</span>'
            f'<span style="color:#f87171;font-family:JetBrains Mono,monospace;font-weight:700;">{row["Avg AQI"]:.1f}</span></div>',
            unsafe_allow_html=True,
        )

with col_b:
    st.markdown("### 🟢 Cleanest Cities")
    best = city_avg.nsmallest(5, "Avg AQI")[["City", "Avg AQI"]]
    for _, row in best.iterrows():
        st.markdown(
            f'<div style="display:flex;justify-content:space-between;align-items:center;padding:12px 16px;'
            f'background:rgba(6,78,59,0.32);border:1px solid rgba(52,211,153,0.28);border-radius:12px;margin:6px 0;">'
            f'<span style="font-weight:600;color:#d1fae5;">🌿 {row["City"]}</span>'
            f'<span style="color:#34d399;font-family:JetBrains Mono,monospace;font-weight:700;">{row["Avg AQI"]:.1f}</span></div>',
            unsafe_allow_html=True,
        )

st.markdown("---")
st.caption("Data: CPCB daily readings via Kaggle (2015–2020) + Synthetic Extended (2020–2026) · Built with Streamlit & Plotly · BreathAnalytics")

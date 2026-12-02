"""
Page 4 — Pollutant Deep Dive
"""
import streamlit as st
import plotly.express as px
from utils.data_loader import load_data, get_cities, POLLUTANTS
from utils.charts import line_pollutant, heatmap_correlation
from utils.theme import apply_theme, render_sidebar_brand, render_page_banner, style_plotly

st.set_page_config(page_title="Pollutant Analysis · BreathAnalytics", page_icon="🔬", layout="wide")
apply_theme()

df = load_data()
cities = get_cities(df)

with st.sidebar:
    render_sidebar_brand("Pollutant Analysis")
    city = st.selectbox("City", cities, index=cities.index("Delhi") if "Delhi" in cities else 0)
    available = [p for p in POLLUTANTS if p in df.columns and df[df["City"] == city][p].notna().sum() > 10]
    pollutant = st.selectbox("Pollutant", available)

render_page_banner(
    "🔬 Pollutant Deep Dive",
    f"Inspecting {pollutant} dynamics, seasonal peaks, and cross-pollutant correlations with AQI in {city}.",
    badge=f"{city} · {pollutant}",
)

city_df = df[df["City"] == city]

# ── Pollutant trend ───────────────────────────────────────────────────────────
st.plotly_chart(line_pollutant(city_df.assign(City=city), city, pollutant), use_container_width=True)

st.markdown("---")
col_a, col_b = st.columns(2)

# ── Correlation heatmap ───────────────────────────────────────────────────────
with col_a:
    st.plotly_chart(heatmap_correlation(city_df.assign(City=city), city, available), use_container_width=True)

# ── Top pollutant contributors bar ───────────────────────────────────────────
with col_b:
    avgs = city_df[available].mean().sort_values(ascending=False).reset_index()
    avgs.columns = ["Pollutant", "Avg Concentration"]
    fig = px.bar(
        avgs,
        x="Avg Concentration",
        y="Pollutant",
        orientation="h",
        template="plotly_dark",
        color="Avg Concentration",
        color_continuous_scale="YlOrRd",
        title=f"Average Pollutant Levels — {city}",
    )
    fig.update_layout(yaxis=dict(autorange="reversed"), coloraxis_showscale=False)
    st.plotly_chart(style_plotly(fig), use_container_width=True)

# ── Seasonal pollutant average ────────────────────────────────────────────────
st.markdown("---")
st.subheader(f"🌦️ Seasonal Pattern — {pollutant}")
seas = city_df.groupby("Season")[pollutant].mean().reindex(["Winter", "Summer", "Monsoon", "Post-Monsoon"]).reset_index()
fig2 = px.bar(
    seas,
    x="Season",
    y=pollutant,
    template="plotly_dark",
    color=pollutant,
    color_continuous_scale="YlOrRd",
    title=f"{pollutant} Average by Season — {city}",
)
fig2.update_layout(coloraxis_showscale=False)
st.plotly_chart(style_plotly(fig2), use_container_width=True)

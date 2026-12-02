"""
Page 2 — City Explorer
"""
import streamlit as st
from utils.data_loader import load_data, get_cities, POLLUTANTS
from utils.charts import line_aqi_trend, heatmap_month_year, donut_aqi_category
from utils.theme import apply_theme, render_sidebar_brand, render_page_banner

st.set_page_config(page_title="City Explorer · BreathAnalytics", page_icon="📊", layout="wide")
apply_theme()

df = load_data()
cities = get_cities(df)

# ── Sidebar controls ──────────────────────────────────────────────────────────
with st.sidebar:
    render_sidebar_brand("City Explorer")
    city = st.selectbox("Select City", cities, index=cities.index("Bengaluru") if "Bengaluru" in cities else 0)
    freq = st.radio("Trend Frequency", ["Daily", "Monthly", "Yearly"], index=1)
    year_range = st.slider("Year Range", 2015, 2020, (2015, 2020))

freq_map = {"Daily": "D", "Monthly": "ME", "Yearly": "YE"}

city_df = df[(df["City"] == city) & (df["Year"].between(*year_range))]

render_page_banner(
    f"📊 {city} — Air Quality Explorer",
    f"Longitudinal AQI trajectory, seasonal heatmap, and category distribution for {city} ({year_range[0]}–{year_range[1]}).",
    badge=f"{freq} Granularity",
)

if city_df.empty:
    st.warning("No records found for this city in the selected year range.")
    st.stop()

# ── Summary cards ─────────────────────────────────────────────────────────────
c1, c2, c3, c4 = st.columns(4)
cards = [
    (c1, "🌫️", f'{city_df["AQI"].mean():.1f}', "Avg AQI"),
    (c2, "🔴", f'{city_df["AQI"].max():.0f}', "Worst AQI"),
    (c3, "🌿", f'{city_df["AQI"].min():.0f}', "Best AQI"),
    (c4, "📅", f'{len(city_df):,}', "Total Days"),
]
for col, icon, val, lbl in cards:
    with col:
        st.markdown(
            f'<div class="kpi-card"><div class="kpi-icon">{icon}</div>'
            f'<div class="kpi-value">{val}</div><div class="kpi-label">{lbl}</div></div>',
            unsafe_allow_html=True,
        )

st.markdown("<br>", unsafe_allow_html=True)

# ── AQI Trend ─────────────────────────────────────────────────────────────────
st.plotly_chart(
    line_aqi_trend(city_df.assign(City=city), city, freq_map[freq]),
    use_container_width=True,
)

# ── Heatmap + Donut ───────────────────────────────────────────────────────────
col_heat, col_donut = st.columns([3, 2])
with col_heat:
    st.plotly_chart(heatmap_month_year(city_df.assign(City=city), city), use_container_width=True)
with col_donut:
    st.plotly_chart(donut_aqi_category(city_df.assign(City=city), city), use_container_width=True)

# ── Best / Worst months ───────────────────────────────────────────────────────
st.markdown("---")
st.markdown("### 📅 Best & Worst Months")
monthly = city_df.groupby("Month_Name")["AQI"].mean().sort_values()
col_b, col_w = st.columns(2)
with col_b:
    st.success(f"🌿 Best month: **{monthly.index[0]}** — Avg AQI {monthly.iloc[0]:.1f}")
with col_w:
    st.error(f"⚠️ Worst month: **{monthly.index[-1]}** — Avg AQI {monthly.iloc[-1]:.1f}")

# ── Raw data preview ──────────────────────────────────────────────────────────
with st.expander("📋 View Raw Data"):
    st.dataframe(
        city_df[["Date", "AQI", "AQI_Bucket"] + [p for p in POLLUTANTS if p in city_df.columns]].reset_index(drop=True),
        use_container_width=True,
    )

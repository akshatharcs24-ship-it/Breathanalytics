"""
Page 7 — COVID-19 Lockdown Impact (2020)
"""
import streamlit as st
import pandas as pd
from utils.data_loader import load_data, get_cities, POLLUTANTS
from utils.charts import line_lockdown_compare
from utils.theme import apply_theme, render_sidebar_brand, render_page_banner

st.set_page_config(page_title="COVID Impact · BreathAnalytics", page_icon="🦠", layout="wide")
apply_theme()

df = load_data()
cities = get_cities(df)

with st.sidebar:
    render_sidebar_brand("COVID-19 Impact")
    city = st.selectbox("City", cities, index=cities.index("Delhi") if "Delhi" in cities else 0)

render_page_banner(
    "🦠 COVID-19 Lockdown Impact on Air Quality",
    "India's national lockdown began 25 March 2020. Compare March–June 2019 (pre-pandemic) vs. March–June 2020 (lockdown).",
    badge=f"{city} · Natural Experiment",
)

city_df = df[df["City"] == city]

# ── AQI comparison line chart ─────────────────────────────────────────────────
st.plotly_chart(line_lockdown_compare(city_df.assign(City=city), city), use_container_width=True)

st.markdown("---")

# ── % Change cards ────────────────────────────────────────────────────────────
st.subheader("📉 Change During Lockdown (Mar–Jun)")

pre19 = city_df[(city_df["Year"] == 2019) & (city_df["Month"].between(3, 6))]
lock20 = city_df[(city_df["Year"] == 2020) & (city_df["Month"].between(3, 6))]

if pre19.empty or lock20.empty:
    st.warning("Not enough 2019/2020 data for this city.")
else:
    cols_to_check = ["AQI"] + [p for p in POLLUTANTS if p in city_df.columns]
    changes = []
    for col in cols_to_check:
        v19 = pre19[col].mean()
        v20 = lock20[col].mean()
        if pd.notna(v19) and pd.notna(v20) and v19 != 0:
            pct = ((v20 - v19) / v19) * 100
            changes.append({"Metric": col, "2019 Avg": round(v19, 2), "2020 Avg": round(v20, 2), "Change %": round(pct, 1)})

    change_df = pd.DataFrame(changes)

    # Metric cards row
    aqi_row = change_df[change_df["Metric"] == "AQI"]
    if not aqi_row.empty:
        pct = aqi_row.iloc[0]["Change %"]
        col1, col2, col3 = st.columns(3)
        col1.metric("2019 Avg AQI (Mar–Jun)", f"{aqi_row.iloc[0]['2019 Avg']:.1f}")
        col2.metric("2020 Avg AQI (Mar–Jun)", f"{aqi_row.iloc[0]['2020 Avg']:.1f}", delta=f"{pct:.1f}%", delta_color="inverse")
        col3.metric(
            "AQI Shift",
            f"{abs(pct):.1f}%" if pct < 0 else f"+{pct:.1f}%",
            delta="Improved 🌿" if pct < 0 else "Worsened ⚠️",
            delta_color="normal" if pct < 0 else "inverse",
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # Full table (Pandas 3 compatible .map instead of deprecated .applymap)
    st.dataframe(
        change_df.style.map(
            lambda x: "color: #34d399; font-weight: 600"
            if isinstance(x, (int, float)) and x < 0
            else ("color: #f87171; font-weight: 600" if isinstance(x, (int, float)) and x > 0 else ""),
            subset=["Change %"],
        ),
        use_container_width=True,
    )

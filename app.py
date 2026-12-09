"""
BreathAnalytics — Main entry point
Run with:  streamlit run app.py
"""
import streamlit as st
from utils.theme import apply_theme, render_sidebar_brand
from utils.data_loader import load_data, POLLUTANTS
from utils.survey_loader import load_survey_data

st.set_page_config(
    page_title="BreathAnalytics · India Air Quality Intelligence",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_theme()

with st.sidebar:
    render_sidebar_brand("CPCB Data & Survey Platform")
    st.caption("Navigate using the pages above or the module cards on the landing page.")

# ── Load live summary stats ───────────────────────────────────────────────────
df = load_data()
survey_df = load_survey_data()

# ── Hero Section ──────────────────────────────────────────────────────────────
st.markdown(
    """
    <div class="hero-box">
        <div class="hero-pill">🌿 Data Exploration &amp; Visualization</div>
        <h1 class="hero-title">BreathAnalytics</h1>
        <p class="hero-subtitle">
            An interactive data analysis and visualization platform exploring CPCB pollution readings across
            Indian cities (2015–2020), lockdown impact, pollutant drivers, Random Forest forecasting,
            and field survey insights comparing public perception against real air quality data.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

cta1, cta2, cta3 = st.columns([1, 1, 2])
with cta1:
    st.page_link("pages/1_🏠_Home.py", label="🚀 Launch Overview Map", use_container_width=True)
with cta2:
    st.page_link("pages/9_📝_Survey_Insights.py", label="📝 View Survey Insights", use_container_width=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Live KPI Strip ────────────────────────────────────────────────────────────
kpis = [
    ("🏙️", f"{df['City'].nunique()}", "Cities Covered", "Pan-India CPCB stations"),
    ("📊", f"{len(df):,}", "Daily Records", f"{df['Year'].min()} – {df['Year'].max()} span"),
    ("🌫️", f"{df['AQI'].mean():.1f}", "National Avg AQI", "Across valid observations"),
    ("🔬", f"{len(POLLUTANTS)}", "Pollutants Tracked", "PM2.5, PM10, NO₂, SO₂ & more"),
    ("📝", f"{survey_df['has_symptoms'].mean()*100:.0f}%", "Report Symptoms", "Field awareness survey"),
]

cols = st.columns(5)
for col, (icon, val, label, sub) in zip(cols, kpis):
    with col:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-icon">{icon}</div>
                <div class="kpi-value">{val}</div>
                <div class="kpi-label">{label}</div>
                <div class="kpi-sub">{sub}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.markdown("<br>", unsafe_allow_html=True)

# ── AQI Scale Reference Strip ─────────────────────────────────────────────────
st.markdown('<div class="section-heading">🎯 CPCB National Air Quality Index Scale</div>', unsafe_allow_html=True)
scale_items = [
    ("Good", "0–50", "#00b050", "#042f2e", "Minimal health impact"),
    ("Satisfactory", "51–100", "#92d050", "#042f2e", "Minor breathing discomfort to sensitive people"),
    ("Moderate", "101–200", "#facc15", "#042f2e", "Discomfort to people with lung/heart issues"),
    ("Poor", "201–300", "#ff9900", "#042f2e", "Discomfort on prolonged exposure"),
    ("Very Poor", "301–400", "#ef4444", "#ffffff", "Respiratory illness on prolonged exposure"),
    ("Severe", "401+", "#991b1b", "#ffffff", "Affects healthy people & seriously impacts existing conditions"),
]
scols = st.columns(6)
for scol, (cat, rng, bg, fg, note) in zip(scols, scale_items):
    with scol:
        st.markdown(
            f"""
            <div style="background:rgba(15,25,20,0.8);border:1px solid rgba(255,255,255,0.08);
                        border-top:4px solid {bg};border-radius:12px;padding:12px 12px;height:100%;">
                <span class="aqi-badge" style="background:{bg};color:{fg};margin-bottom:6px;">{cat}</span>
                <div style="font-family:'JetBrains Mono',monospace;font-size:0.9rem;font-weight:700;color:#ecfdf5;">{rng}</div>
                <div style="font-size:0.75rem;color:#9ca3af;margin-top:4px;line-height:1.35;">{note}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.markdown("---")

# ── Interactive Module Grid ───────────────────────────────────────────────────
st.markdown('<div class="section-heading">🧭 Explore Dashboard Modules</div>', unsafe_allow_html=True)

modules = [
    # ── Analysis & Visualisation ──────────────────────────────────────────────
    ("pages/1_🏠_Home.py",                "🏠 City Overview & Map",  "Geo-bubble map of all 26 cities, overall KPIs, and cleanest vs. most polluted rankings."),
    ("pages/2_📊_City_Explorer.py",       "📊 City Explorer",        "Deep-dive into any city with daily/monthly/yearly AQI trends, heatmaps, and category splits."),
    ("pages/3_🏙️_City_Comparison.py",    "🏙️ City Comparison",     "Compare up to 5 cities side-by-side with box plots, rankings, and year-wise bars."),
    ("pages/4_🔬_Pollutant_Analysis.py",  "🔬 Pollutant Deep Dive",  "Inspect 12 pollutants, correlation heatmaps with AQI, and seasonal concentration shifts."),
    ("pages/5_🌡️_Seasonal_Trends.py",    "🌡️ Seasonal Trends",     "Discover Winter, Summer, Monsoon, and Post-Monsoon cycles plus year-on-year changes."),
    ("pages/6_🔥_Hotspot_Finder.py",      "🔥 Hotspot Finder",       "Identify high-risk cities and months with the highest counts of Poor to Severe air days."),
    ("pages/7_🦠_COVID_Impact.py",        "🦠 COVID-19 Impact",      "Compare pre-lockdown (2019) vs. national lockdown (2020) air quality improvements."),
    ("pages/8_🤖_AQI_Forecast.py",        "🤖 AQI Forecast (ML)",    "Random Forest prediction model with feature importance and N-day forward projection."),
    ("pages/9_📝_Survey_Insights.py",     "📝 Survey Insights",      "Explore field survey findings on symptoms, AQI awareness, EV readiness & CPCB comparison."),
]

for row_start in range(0, len(modules), 3):
    row_cols = st.columns(3)
    for col, (page_path, title, desc) in zip(row_cols, modules[row_start : row_start + 3]):
        with col:
            st.markdown(
                f"""
                <div class="nav-card">
                    <div class="nav-card-title">{title}</div>
                    <div class="nav-card-desc">{desc}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.page_link(page_path, label=f"Open {title.split(' ', 1)[1]} →", use_container_width=True)

st.markdown(
    """
    <div class="footer-note">
        BreathAnalytics · Dataset: CPCB Daily Air Quality Readings (2015–2020) &amp; Primary Awareness Survey
    </div>
    """,
    unsafe_allow_html=True,
)

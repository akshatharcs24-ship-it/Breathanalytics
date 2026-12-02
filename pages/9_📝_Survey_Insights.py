"""
Page 9 — Survey Insights & CPCB Cross-Analysis
Visualizes the collected BreathAnalytics Air Quality Awareness Survey responses
and benchmarks public perception against historical CPCB readings.
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from utils.data_loader import load_data, POLLUTANTS
from utils.survey_loader import load_survey_data
from utils.theme import apply_theme, render_sidebar_brand, render_page_banner, style_plotly

st.set_page_config(page_title="Survey Insights · BreathAnalytics", page_icon="📝", layout="wide")
apply_theme()

df_raw = load_survey_data()
cpcb_df = load_data()

# ── Sidebar filters ───────────────────────────────────────────────────────────
with st.sidebar:
    render_sidebar_brand("Survey Analytics")
    age_opts = sorted(df_raw["age_group"].dropna().unique().tolist())
    occ_opts = sorted(df_raw["occupation"].dropna().unique().tolist())
    sel_ages = st.multiselect("Filter Age Group", age_opts, default=age_opts)
    sel_occ = st.multiselect("Filter Occupation", occ_opts, default=occ_opts)

df = df_raw.copy()
if sel_ages:
    df = df[df["age_group"].isin(sel_ages)]
if sel_occ:
    df = df[df["occupation"].isin(sel_occ)]

cities_str = ", ".join(sorted(df_raw["city"].dropna().unique().tolist()))
render_page_banner(
    "📝 Public Survey Insights & Reality Check",
    f"Analysis of field survey responses ({cities_str}) across health symptoms, AQI awareness, transport habits, and CPCB data.",
    badge=f"Survey Analytics · {cities_str}",
)

if df.empty:
    st.warning("No survey responses match the selected sidebar filters.")
    st.stop()

# ── Top KPI Cards ─────────────────────────────────────────────────────────────
sym_pct = df["has_symptoms"].mean() * 100
avg_concern = df["concern_level"].mean()
no_app_pct = df["uses_aqi_app"].isin(["No, I don't use any", "I didn't know such apps exist"]).mean() * 100
useful_series = df["dashboard_useful"].dropna()
useful_pct = (
    useful_series.isin(["Yes, very useful", "Somewhat useful"]).mean() * 100
    if not useful_series.empty
    else 0.0
)

ev_ready_pct = df["ev_switch"].isin(["Yes, definitely", "I already use them"]).mean() * 100

k1, k2, k3, k4, k5 = st.columns(5)
kpis = [
    (k1, "🚌", f"{ev_ready_pct:.0f}%", "EV / Transit Ready", "Willing or already using"),
    (k2, "🤒", f"{sym_pct:.0f}%", "Report Symptoms", "Pollution-related symptoms"),
    (k3, "😟", f"{avg_concern:.1f} / 10", "Avg Concern", "Air pollution concern"),
    (k4, "📱", f"{no_app_pct:.0f}%", "No AQI App Used", "Awareness gap"),
    (k5, "📊", f"{useful_pct:.0f}%", "Want Dashboard", "Find AQI tool useful"),
]
for col, icon, val, lbl, sub in kpis:
    with col:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-icon">{icon}</div>
                <div class="kpi-value">{val}</div>
                <div class="kpi-label">{lbl}</div>
                <div class="kpi-sub">{sub}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.markdown("<br>", unsafe_allow_html=True)

tab1, tab2, tab3, tab4 = st.tabs([
    "👥 Demographics & Sentiment",
    "🫁 Health & Lifestyle",
    "🧠 Awareness & App Gap",
    "🔍 Survey vs. CPCB Data",
])

# ══════════════════════════════════════════════════════════════════════════════
# TAB 1 — Demographics & Sentiment
# ══════════════════════════════════════════════════════════════════════════════
with tab1:
    c1, c2 = st.columns(2)
    with c1:
        age_counts = df["age_group"].value_counts().reset_index()
        age_counts.columns = ["Age Group", "Count"]
        fig_age = px.pie(
            age_counts,
            names="Age Group",
            values="Count",
            hole=0.48,
            title="Respondent Age Distribution",
            color_discrete_sequence=px.colors.sequential.Emrld_r,
        )
        st.plotly_chart(style_plotly(fig_age), use_container_width=True)

    with c2:
        occ_counts = df["occupation"].value_counts().reset_index()
        occ_counts.columns = ["Occupation", "Count"]
        fig_occ = px.bar(
            occ_counts,
            x="Occupation",
            y="Count",
            title="Respondent Occupation Split",
            color="Count",
            color_continuous_scale="Greens",
        )
        fig_occ.update_layout(coloraxis_showscale=False)
        st.plotly_chart(style_plotly(fig_occ), use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        concern_counts = df["concern_level"].value_counts().sort_index().reset_index()
        concern_counts.columns = ["Concern Score (1–10)", "Respondents"]
        fig_con = px.bar(
            concern_counts,
            x="Concern Score (1–10)",
            y="Respondents",
            title="How Concerned Are Respondents? (1 = Low, 10 = Extreme)",
            color="Respondents",
            color_continuous_scale="Greens",
        )
        fig_con.update_layout(coloraxis_showscale=False, xaxis=dict(dtick=1))
        st.plotly_chart(style_plotly(fig_con), use_container_width=True)

    with c4:
        gov_order = ["Very Dissatisfied", "Dissatisfied", "Neutral", "Satisfied", "Very Satisfied"]
        gov_counts = df["govt_satisfaction"].value_counts().reindex(gov_order, fill_value=0).reset_index()
        gov_counts.columns = ["Satisfaction", "Respondents"]
        gov_colors = ["#ef4444", "#fb923c", "#facc15", "#84cc16", "#22c55e"]
        fig_gov = go.Figure(
            go.Bar(
                x=gov_counts["Satisfaction"],
                y=gov_counts["Respondents"],
                marker_color=gov_colors,
            )
        )
        fig_gov.update_layout(title="Satisfaction with Government Air Quality Action")
        st.plotly_chart(style_plotly(fig_gov), use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# TAB 2 — Health & Lifestyle
# ══════════════════════════════════════════════════════════════════════════════
with tab2:
    h1, h2 = st.columns(2)

    with h1:
        sym_exploded = df["symptoms"].dropna().str.split(r"\s*,\s*").explode()
        sym_counts = sym_exploded.value_counts().reset_index()
        sym_counts.columns = ["Symptom", "Mentions"]
        fig_sym = px.bar(
            sym_counts,
            x="Mentions",
            y="Symptom",
            orientation="h",
            title="Self-Reported Pollution Symptoms (Multi-Select)",
            color="Mentions",
            color_continuous_scale="YlOrRd",
        )
        fig_sym.update_layout(yaxis=dict(autorange="reversed"), coloraxis_showscale=False)
        st.plotly_chart(style_plotly(fig_sym), use_container_width=True)

    with h2:
        prec_counts = df["precautions"].value_counts().reset_index()
        prec_counts.columns = ["Precaution", "Respondents"]
        fig_prec = px.bar(
            prec_counts,
            x="Respondents",
            y="Precaution",
            orientation="h",
            title="Precautions Taken Against Air Pollution",
            color="Respondents",
            color_continuous_scale="Greens",
        )
        fig_prec.update_layout(yaxis=dict(autorange="reversed"), coloraxis_showscale=False)
        st.plotly_chart(style_plotly(fig_prec), use_container_width=True)

    h3, h4 = st.columns(2)
    with h3:
        vuln_counts = df["vulnerable_family_clean"].value_counts().reset_index()
        vuln_counts.columns = ["Vulnerability Group", "Respondents"]
        fig_vuln = px.pie(
            vuln_counts,
            names="Vulnerability Group",
            values="Respondents",
            hole=0.48,
            title="Vulnerable Family Members in Household",
            color_discrete_sequence=["#64748b", "#ef4444", "#fb923c", "#facc15"],
        )
        st.plotly_chart(style_plotly(fig_vuln), use_container_width=True)

    with h4:
        tr_ev = df.groupby(["transport_mode", "ev_switch"]).size().reset_index(name="Count")
        fig_tr = px.bar(
            tr_ev,
            x="transport_mode",
            y="Count",
            color="ev_switch",
            barmode="stack",
            title="Primary Transport Mode vs. Willingness to Switch to EV / Public Transit",
            color_discrete_sequence=["#34d399", "#fbbf24", "#60a5fa", "#f87171"],
        )
        fig_tr.update_layout(xaxis_title="Current Mode", legend_title="Would Switch?")
        st.plotly_chart(style_plotly(fig_tr), use_container_width=True)

    h5, h6 = st.columns(2)
    with h5:
        ind_counts = df["indoor_polluted"].value_counts().reset_index()
        ind_counts.columns = ["Response", "Count"]
        fig_ind = px.bar(
            ind_counts,
            x="Response",
            y="Count",
            title="Do You Think Indoor Air Is Polluted?",
            color="Count",
            color_continuous_scale="Tealgrn",
        )
        fig_ind.update_layout(coloraxis_showscale=False)
        st.plotly_chart(style_plotly(fig_ind), use_container_width=True)

    with h6:
        out_sym = df.groupby("outdoor_freq")["symptom_count"].mean().reindex(
            ["Rarely", "1–2 times a week", "3–5 times a week", "Daily"]
        ).dropna().reset_index()
        out_sym.columns = ["Traffic Exposure", "Avg Symptoms Reported"]
        fig_out = px.line(
            out_sym,
            x="Traffic Exposure",
            y="Avg Symptoms Reported",
            markers=True,
            title="Traffic Exposure Frequency vs. Avg Symptoms Reported",
            color_discrete_sequence=["#fb923c"],
        )
        fig_out.update_traces(line_width=3, marker_size=9)
        st.plotly_chart(style_plotly(fig_out), use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# TAB 3 — Awareness & App Gap
# ══════════════════════════════════════════════════════════════════════════════
with tab3:
    a1, a2 = st.columns(2)
    with a1:
        aware_order = [
            "Not aware at all",
            "Slightly aware — I've heard of it",
            "Moderately aware — I understand the basics",
            "Very aware — I follow it regularly",
        ]
        aware_counts = df["aqi_awareness"].value_counts().reindex(aware_order, fill_value=0).reset_index()
        aware_counts.columns = ["Awareness Level", "Respondents"]
        fig_aw = px.bar(
            aware_counts,
            x="Respondents",
            y="Awareness Level",
            orientation="h",
            title="AQI & Health Effects Awareness",
            color="Respondents",
            color_continuous_scale="Greens",
        )
        fig_aw.update_layout(coloraxis_showscale=False)
        st.plotly_chart(style_plotly(fig_aw), use_container_width=True)

    with a2:
        chk_order = ["Never", "Rarely", "Sometimes", "Yes, regularly"]
        chk_counts = df["checks_aqi"].value_counts().reindex(chk_order, fill_value=0).reset_index()
        chk_counts.columns = ["Frequency", "Respondents"]
        fig_chk = px.bar(
            chk_counts,
            x="Frequency",
            y="Respondents",
            title="How Often Do Respondents Check AQI Before Going Out?",
            color="Respondents",
            color_continuous_scale="Tealgrn",
        )
        fig_chk.update_layout(coloraxis_showscale=False)
        st.plotly_chart(style_plotly(fig_chk), use_container_width=True)

    a3, a4 = st.columns(2)
    with a3:
        app_counts = df["uses_aqi_app"].value_counts().reset_index()
        app_counts.columns = ["App Usage", "Respondents"]
        fig_app = px.pie(
            app_counts,
            names="App Usage",
            values="Respondents",
            hole=0.45,
            title="Current AQI Tracking App Adoption",
            color_discrete_sequence=["#ef4444", "#fb923c", "#34d399", "#10b981"],
        )
        st.plotly_chart(style_plotly(fig_app), use_container_width=True)

    with a4:
        dash_counts = df["dashboard_useful"].dropna().value_counts().reset_index()
        dash_counts.columns = ["Usefulness", "Respondents"]
        fig_dash = px.pie(
            dash_counts,
            names="Usefulness",
            values="Respondents",
            hole=0.45,
            title="Would a Real-Time Indian AQI Dashboard Be Useful?",
            color_discrete_sequence=["#34d399", "#10b981", "#facc15", "#64748b"],
        )
        st.plotly_chart(style_plotly(fig_dash), use_container_width=True)

    # Green initiative & Doctor advice
    a5, a6 = st.columns(2)
    with a5:
        gr_counts = df["green_initiative"].value_counts().reset_index()
        gr_counts.columns = ["Participation", "Respondents"]
        fig_gr = px.bar(
            gr_counts,
            x="Participation",
            y="Respondents",
            title="Tree Planting & Green Initiative Participation",
            color="Respondents",
            color_continuous_scale="Greens",
        )
        fig_gr.update_layout(coloraxis_showscale=False)
        st.plotly_chart(style_plotly(fig_gr), use_container_width=True)

    with a6:
        doc_counts = df["doctor_advised"].value_counts().reset_index()
        doc_counts.columns = ["Medical Advice", "Respondents"]
        fig_doc = px.bar(
            doc_counts,
            x="Medical Advice",
            y="Respondents",
            title="Has a Doctor Ever Advised Air Quality Precautions?",
            color="Respondents",
            color_continuous_scale="YlGn",
        )
        fig_doc.update_layout(coloraxis_showscale=False)
        st.plotly_chart(style_plotly(fig_doc), use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# TAB 4 — Survey vs. CPCB Data Cross-Comparison
# ══════════════════════════════════════════════════════════════════════════════
with tab4:
    survey_cities = [c for c in df["city"].dropna().unique() if c in cpcb_df["City"].unique()]
    target_city = st.selectbox("Select Survey City to Compare Against CPCB Readings", survey_cities or ["Bengaluru"])

    city_cpcb = cpcb_df[cpcb_df["City"] == target_city]
    city_surv = df[df["city"] == target_city]

    st.markdown(f"### 🏙️ Public Perception vs. Measured CPCB Data — **{target_city}**")

    # 1. AQI Category Split: Survey Perceived vs Historical CPCB
    buckets = ["Good", "Satisfactory", "Moderate", "Poor", "Very Poor", "Severe"]
    surv_dist = city_surv["perceived_bucket"].value_counts(normalize=True).reindex(buckets, fill_value=0) * 100
    cpcb_dist = city_cpcb["AQI_Bucket"].value_counts(normalize=True).reindex(buckets, fill_value=0) * 100

    comp_df = pd.DataFrame({
        "AQI Category": buckets,
        "Survey Perception (%)": surv_dist.values.round(1),
        "CPCB Actual Days (%)": cpcb_dist.values.round(1),
    })

    fig_cmp = go.Figure()
    fig_cmp.add_trace(go.Bar(name="Survey Perception (%)", x=comp_df["AQI Category"], y=comp_df["Survey Perception (%)"], marker_color="#34d399"))
    fig_cmp.add_trace(go.Bar(name="Actual CPCB Days (%)", x=comp_df["AQI Category"], y=comp_df["CPCB Actual Days (%)"], marker_color="#fb923c"))
    fig_cmp.update_layout(
        barmode="group",
        title=f"Perceived Air Quality vs. CPCB Historical Category Split ({target_city})",
        yaxis_title="Percentage (%)",
    )
    st.plotly_chart(style_plotly(fig_cmp), use_container_width=True)

    # Key insight banner
    actual_mean = city_cpcb["AQI"].mean()
    sat_mod_surv = surv_dist["Good"] + surv_dist["Satisfactory"] + surv_dist["Moderate"]
    sat_mod_cpcb = cpcb_dist["Good"] + cpcb_dist["Satisfactory"] + cpcb_dist["Moderate"]
    st.info(
        f"**Alignment Insight ({target_city}):** Historical CPCB mean AQI is **{actual_mean:.1f}** "
        f"(with **{sat_mod_cpcb:.1f}%** of days in Good/Satisfactory/Moderate), closely matching respondents' "
        f"lived perception where **{sat_mod_surv:.1f}%** rated air quality as Good, Satisfactory, or Moderate."
    )

    st.markdown("---")
    c_left, c_right = st.columns(2)

    # 2. COVID Lockdown Perception vs Actual CPCB Drop
    with c_left:
        cov_counts = city_surv["covid_perception"].dropna().value_counts().reset_index()
        cov_counts.columns = ["Lockdown Perception", "Respondents"]
        fig_cov = px.pie(
            cov_counts,
            names="Lockdown Perception",
            values="Respondents",
            hole=0.45,
            title=f"Survey: COVID Lockdown Impact in {target_city}",
            color_discrete_sequence=["#34d399", "#64748b", "#fbbf24", "#ef4444"],
        )
        st.plotly_chart(style_plotly(fig_cov), use_container_width=True)

        pre19 = city_cpcb[(city_cpcb["Year"] == 2019) & (city_cpcb["Month"].between(3, 6))]["AQI"].mean()
        lock20 = city_cpcb[(city_cpcb["Year"] == 2020) & (city_cpcb["Month"].between(3, 6))]["AQI"].mean()
        if pd.notna(pre19) and pd.notna(lock20) and pre19 > 0:
            pct_drop = ((lock20 - pre19) / pre19) * 100
            st.success(
                f"**Measured CPCB Lockdown Reality ({target_city}):** Avg AQI dropped from **{pre19:.1f}** (Mar–Jun 2019) "
                f"to **{lock20:.1f}** (Mar–Jun 2020) — a **{abs(pct_drop):.1f}% reduction**, confirming the plurality survey perception."
            )

    # 3. Known Pollutant vs Actual Top Pollutant Correlates
    with c_right:
        pol_counts = city_surv["known_pollutant"].value_counts().reset_index()
        pol_counts.columns = ["Perceived Harmful Pollutant", "Respondents"]
        fig_pol = px.bar(
            pol_counts,
            x="Respondents",
            y="Perceived Harmful Pollutant",
            orientation="h",
            title=f"Survey: Most Harmful Pollutant in {target_city}",
            color="Respondents",
            color_continuous_scale="YlOrRd",
        )
        fig_pol.update_layout(yaxis=dict(autorange="reversed"), coloraxis_showscale=False)
        st.plotly_chart(style_plotly(fig_pol), use_container_width=True)

        avail_pol = [p for p in POLLUTANTS if p in city_cpcb.columns and city_cpcb[p].notna().sum() > 20]
        corr_aqi = city_cpcb[avail_pol + ["AQI"]].corr()["AQI"].drop("AQI").sort_values(ascending=False)
        if not corr_aqi.empty:
            top1, top2 = corr_aqi.index[0], corr_aqi.index[1] if len(corr_aqi) > 1 else corr_aqi.index[0]
            idk_pct = (city_surv["known_pollutant"] == "I don't know").mean() * 100
            st.warning(
                f"**Knowledge Gap ({target_city}):** **{idk_pct:.0f}%** "
                f"of respondents answered *\"I don't know\"*. In CPCB data for {target_city}, **{top1}** (r = {corr_aqi[top1]:.2f}) "
                f"and **{top2}** (r = {corr_aqi[top2]:.2f}) show the strongest correlation with AQI."
            )

    st.markdown("---")

    # Qualitative suggestions
    st.subheader("💬 Community Suggestions & Feedback")
    skip_words = {"nothing", "no", "none", "na", "n/a", ".", "-", ""}
    comments = [
        s for s in df["suggestions"].dropna().astype(str).tolist()
        if s.strip().lower() not in skip_words and len(s.strip()) > 2
    ]
    if comments:
        for c in comments:
            st.markdown(
                f'<div style="background:rgba(16,28,22,0.85);border-left:3px solid #34d399;'
                f'border-radius:8px;padding:10px 14px;margin:6px 0;color:#e2e8f0;font-size:0.92rem;">'
                f'“{c}”</div>',
                unsafe_allow_html=True,
            )
    else:
        st.caption("No detailed text comments for this filter.")

    st.markdown("<br>", unsafe_allow_html=True)
    anon_df = df.drop(columns=["name"], errors="ignore")
    with st.expander("🗂️ View Anonymized Survey Table"):
        st.dataframe(anon_df, use_container_width=True)

    st.download_button(
        label="⬇️ Download Cleaned & Anonymized Survey Data (CSV)",
        data=anon_df.to_csv(index=False).encode("utf-8"),
        file_name="breathanalytics_survey_cleaned.csv",
        mime="text/csv",
        use_container_width=True,
    )

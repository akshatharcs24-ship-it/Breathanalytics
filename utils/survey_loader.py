"""
survey_loader.py
Loads and cleans the BreathAnalytics Google Forms survey Excel export.
"""

import os
import pandas as pd
import streamlit as st

SURVEY_XLSX_PATH = os.path.join(
    os.path.dirname(__file__),
    "..",
    "data",
    "Breathalytics — Air Quality Awareness Survey (Responses).xlsx",
)

# Short, clean internal column names mapped from the exact Google Form headers
COLUMN_MAP = {
    "Timestamp": "timestamp",
    "Name": "name",
    "Age Group?": "age_group",
    "City you currently live in?": "city",
    "Occupation?": "occupation",
    "Your Air Quality Experience?": "perceived_aqi",
    "Have you experienced any of the following symptoms that you attribute to air pollution?": "symptoms",
    "How often do you go outdoors in areas with heavy traffic or pollution?": "outdoor_freq",
    "How aware are you of AQI (Air Quality Index) and its health effects?": "aqi_awareness",
    "Do you check the AQI before planning outdoor activities?": "checks_aqi",
    "Which precautions do you take against air pollution?": "precautions",
    "On a scale of 1–10, how concerned are you about air pollution in India?": "concern_level",
    "How satisfied are you with government actions to improve air quality?": "govt_satisfaction",
    "Do you think the air inside your home is polluted?": "indoor_polluted",
    "What is your primary cooking fuel at home?": "cooking_fuel",
    "What is your primary mode of transport?": "transport_mode",
    "Would you switch to public transport or an EV if it reduced pollution?": "ev_switch",
    "Do you know which pollutant is most harmful in your city?": "known_pollutant",
    "Did air quality in your city worsen during COVID-19 lockdowns or improve?": "covid_perception",
    "Have you ever planted trees or participated in any green initiative?": "green_initiative",
    "Do you use any app to track air quality?": "uses_aqi_app",
    "Would you find a real-time AQI dashboard for Indian cities useful?": "dashboard_useful",
    "Do you have any family members who are especially vulnerable to air pollution?": "vulnerable_family",
    "Has a doctor ever advised you to take precautions due to air quality?": "doctor_advised",
    "Any suggestions or comments about improving air quality?": "suggestions",
}

PERCEIVED_BUCKET_MAP = {
    "Good — Air is clean, no issues": "Good",
    "Satisfactory — Mostly fine, minor issues": "Satisfactory",
    "Moderate — Noticeable but tolerable": "Moderate",
    "Poor — Causes discomfort": "Poor",
    "Very Poor — Severe health effects": "Very Poor",
    "Severe — Hazardous conditions": "Severe",
}


@st.cache_data(show_spinner="Loading survey responses...")
def load_survey_data() -> pd.DataFrame:
    """Load the survey Excel workbook and normalize columns and derived fields."""
    if not os.path.exists(SURVEY_XLSX_PATH):
        st.error(f"Survey file not found at `{SURVEY_XLSX_PATH}`.")
        st.stop()

    df = pd.read_excel(SURVEY_XLSX_PATH)
    df.columns = df.columns.str.strip()
    df = df.rename(columns=COLUMN_MAP)

    # Trim whitespace on string columns while preserving NaNs
    for col in df.select_dtypes(include="object").columns:
        df[col] = df[col].apply(lambda x: x.strip() if isinstance(x, str) else x)
    for col in df.select_dtypes(include="string").columns:
        df[col] = df[col].str.strip()

    if "perceived_aqi" in df.columns:
        df["perceived_bucket"] = df["perceived_aqi"].map(PERCEIVED_BUCKET_MAP).fillna(df["perceived_aqi"])

    if "symptoms" in df.columns:
        df["has_symptoms"] = df["symptoms"].fillna("No symptoms").ne("No symptoms")
        df["symptom_count"] = df["symptoms"].fillna("").apply(
            lambda s: 0 if (not s or s == "No symptoms") else len([x for x in s.split(",") if x.strip()])
        )

    if "vulnerable_family" in df.columns:
        df["vulnerable_family_clean"] = df["vulnerable_family"].fillna("None reported")

    return df

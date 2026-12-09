"""
data_loader.py
Loads and cleans the CPCB air quality dataset.
Place your downloaded CSV as:  breathalytics/data/city_day.csv
Kaggle dataset: https://www.kaggle.com/datasets/rohanrao/air-quality-data-in-india
"""

import pandas as pd
import numpy as np
import os
import streamlit as st

# Use full dataset (2015–2026) if available, fall back to original
_FULL_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "city_day_full.csv")
_ORIG_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "city_day.csv")
DATA_PATH  = _FULL_PATH if os.path.exists(_FULL_PATH) else _ORIG_PATH

AQI_COLORS = {
    "Good":      "#00b050",
    "Satisfactory": "#92d050",
    "Moderate":  "#ffff00",
    "Poor":      "#ff9900",
    "Very Poor": "#ff0000",
    "Severe":    "#c00000",
}

SEASONS = {
    12: "Winter", 1: "Winter", 2: "Winter",
    3: "Summer", 4: "Summer", 5: "Summer",
    6: "Monsoon", 7: "Monsoon", 8: "Monsoon", 9: "Monsoon",
    10: "Post-Monsoon", 11: "Post-Monsoon",
}

POLLUTANTS = ["PM2.5", "PM10", "NO", "NO2", "NOx", "NH3", "CO", "SO2", "O3", "Benzene", "Toluene", "Xylene"]

CITY_COORDS = {
    "Ahmedabad": (23.0225, 72.5714),
    "Aizawl": (23.7271, 92.7176),
    "Amaravati": (16.5062, 80.6480),
    "Amritsar": (31.6340, 74.8723),
    "Bengaluru": (12.9716, 77.5946),
    "Bhopal": (23.2599, 77.4126),
    "Brajrajnagar": (21.8256, 83.9182),
    "Chandigarh": (30.7333, 76.7794),
    "Chennai": (13.0827, 80.2707),
    "Coimbatore": (11.0168, 76.9558),
    "Delhi": (28.6139, 77.2090),
    "Ernakulam": (9.9816, 76.2999),
    "Gurugram": (28.4595, 77.0266),
    "Guwahati": (26.1445, 91.7362),
    "Hyderabad": (17.3850, 78.4867),
    "Jaipur": (26.9124, 75.7873),
    "Jorapokhar": (23.7041, 86.4137),
    "Kochi": (9.9312, 76.2673),
    "Kolkata": (22.5726, 88.3639),
    "Lucknow": (26.8467, 80.9462),
    "Mumbai": (19.0760, 72.8777),
    "Patna": (25.5941, 85.1376),
    "Shillong": (25.5788, 91.8933),
    "Talcher": (20.9501, 85.2168),
    "Thiruvananthapuram": (8.5241, 76.9366),
    "Visakhapatnam": (17.6868, 83.2185),
}


@st.cache_data(show_spinner="Loading dataset...")
def load_data() -> pd.DataFrame:
    """Load, parse and clean the dataset. Returns a clean DataFrame."""
    if not os.path.exists(DATA_PATH):
        st.error(
            "Dataset not found!  \n"
            "Download **city_day.csv** from "
            "https://www.kaggle.com/datasets/rohanrao/air-quality-data-in-india "
            "and place it in the `data/` folder."
        )
        st.stop()

    df = pd.read_csv(DATA_PATH, parse_dates=["Date"])

    # --- Basic cleaning ---
    df.columns = df.columns.str.strip()
    df["City"] = df["City"].str.strip().str.title()

    # Drop rows with no AQI at all
    df = df.dropna(subset=["AQI"])

    # Fill numeric pollutant NaNs with city-month median
    for col in POLLUTANTS:
        if col in df.columns:
            df[col] = df.groupby(["City", df["Date"].dt.month])[col].transform(
                lambda x: x.fillna(x.median())
            )

    # --- Derived columns ---
    df["Year"]   = df["Date"].dt.year
    df["Month"]  = df["Date"].dt.month
    df["Month_Name"] = df["Date"].dt.strftime("%b")
    df["Season"] = df["Month"].map(SEASONS)

    # Normalise AQI_Bucket capitalisation
    if "AQI_Bucket" in df.columns:
        df["AQI_Bucket"] = df["AQI_Bucket"].str.strip().str.title()

    return df


def get_cities(df: pd.DataFrame):
    return sorted(df["City"].unique().tolist())


def get_years(df: pd.DataFrame):
    return sorted(df["Year"].unique().tolist())

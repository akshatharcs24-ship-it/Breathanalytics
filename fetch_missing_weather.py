"""
Fetch weather for the 16 cities missing from weather_data.csv
"""
import pandas as pd
import requests
import time
import urllib3
import os

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")

MISSING_CITIES = {
    "Brajrajnagar":      (21.8256, 83.9182),
    "Chandigarh":        (30.7333, 76.7794),
    "Gurugram":          (28.4595, 77.0266),
    "Guwahati":          (26.1445, 91.7362),
    "Hyderabad":         (17.3850, 78.4867),
    "Jaipur":            (26.9124, 75.7873),
    "Jorapokhar":        (23.7041, 86.4137),
    "Kochi":             (9.9312,  76.2673),
    "Kolkata":           (22.5726, 88.3639),
    "Lucknow":           (26.8467, 80.9462),
    "Mumbai":            (19.0760, 72.8777),
    "Patna":             (25.5941, 85.1376),
    "Shillong":          (25.5788, 91.8933),
    "Talcher":           (20.9501, 85.2168),
    "Thiruvananthapuram":(8.5241,  76.9366),
    "Visakhapatnam":     (17.6868, 83.2185),
}

def fetch_weather(city, lat, lon):
    url = "https://archive-api.open-meteo.com/v1/archive"
    params = {
        "latitude": lat, "longitude": lon,
        "start_date": "2015-01-01", "end_date": "2026-11-30",
        "daily": "temperature_2m_mean,relative_humidity_2m_mean,precipitation_sum,wind_speed_10m_mean",
        "timezone": "Asia/Kolkata",
    }
    try:
        r = requests.get(url, params=params, timeout=40, verify=False)
        r.raise_for_status()
        d = r.json().get("daily", {})
        return pd.DataFrame({
            "City": city, "Date": pd.to_datetime(d["time"]),
            "Temperature": d.get("temperature_2m_mean"),
            "Humidity": d.get("relative_humidity_2m_mean"),
            "Precipitation": d.get("precipitation_sum"),
            "Wind_Speed": d.get("wind_speed_10m_mean"),
        })
    except Exception as e:
        print(f"   Error: {e}")
        return None

print("Fetching weather for 16 missing cities...")
new_frames = []

for i, (city, (lat, lon)) in enumerate(MISSING_CITIES.items(), 1):
    print(f"[{i:2d}/16] {city:<22}", end=" ", flush=True)
    df = fetch_weather(city, lat, lon)
    if df is not None:
        new_frames.append(df)
        print(f"✅  {len(df):,} days")
    else:
        print("❌  failed")
    time.sleep(3)  # longer delay to avoid rate limit

if new_frames:
    # Append to existing weather file
    existing = pd.read_csv(os.path.join(DATA_DIR, "weather_data.csv"), parse_dates=["Date"])
    new_df   = pd.concat(new_frames, ignore_index=True)
    combined = pd.concat([existing, new_df], ignore_index=True)
    combined = combined.sort_values(["City", "Date"]).reset_index(drop=True)
    combined.to_csv(os.path.join(DATA_DIR, "weather_data.csv"), index=False)
    print(f"\n✅ weather_data.csv updated")
    print(f"   Total rows: {len(combined):,}")
    print(f"   Cities:     {combined['City'].nunique()}/26")

    # Re-merge into city_day_full.csv
    full = pd.read_csv(os.path.join(DATA_DIR, "city_day_full.csv"), parse_dates=["Date"])
    # Drop old weather cols and re-merge
    for col in ["Temperature","Humidity","Precipitation","Wind_Speed"]:
        if col in full.columns:
            full = full.drop(columns=[col])
    full = full.merge(
        combined[["City","Date","Temperature","Humidity","Precipitation","Wind_Speed"]],
        on=["City","Date"], how="left"
    )
    full.to_csv(os.path.join(DATA_DIR, "city_day_full.csv"), index=False)
    print(f"   city_day_full.csv re-merged: {full['Temperature'].notna().sum():,} rows with temperature")
else:
    print("\n❌ No new data fetched")

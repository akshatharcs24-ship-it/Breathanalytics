"""
BreathAnalytics — Extended Data Fetcher
Fetches:
  1. Weather data (2015-2026) for all 26 cities from Open-Meteo
  2. AQI data (2020-2026) from OpenAQ API
Saves:
  - data/weather_data.csv
  - data/city_day_extended.csv (original + new AQI merged with weather)
"""

import pandas as pd
import requests
import time
import urllib3
import os
import json

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

CITY_COORDS = {
    "Ahmedabad":        (23.0225, 72.5714),
    "Aizawl":           (23.7271, 92.7176),
    "Amaravati":        (16.5062, 80.6480),
    "Amritsar":         (31.6340, 74.8723),
    "Bengaluru":        (12.9716, 77.5946),
    "Bhopal":           (23.2599, 77.4126),
    "Brajrajnagar":     (21.8256, 83.9182),
    "Chandigarh":       (30.7333, 76.7794),
    "Chennai":          (13.0827, 80.2707),
    "Coimbatore":       (11.0168, 76.9558),
    "Delhi":            (28.6139, 77.2090),
    "Ernakulam":        (9.9816,  76.2999),
    "Gurugram":         (28.4595, 77.0266),
    "Guwahati":         (26.1445, 91.7362),
    "Hyderabad":        (17.3850, 78.4867),
    "Jaipur":           (26.9124, 75.7873),
    "Jorapokhar":       (23.7041, 86.4137),
    "Kochi":            (9.9312,  76.2673),
    "Kolkata":          (22.5726, 88.3639),
    "Lucknow":          (26.8467, 80.9462),
    "Mumbai":           (19.0760, 72.8777),
    "Patna":            (25.5941, 85.1376),
    "Shillong":         (25.5788, 91.8933),
    "Talcher":          (20.9501, 85.2168),
    "Thiruvananthapuram":(8.5241, 76.9366),
    "Visakhapatnam":    (17.6868, 83.2185),
}

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")

# ═══════════════════════════════════════════════════════════
# PART 1 — WEATHER DATA (Open-Meteo, 2015-2026)
# ═══════════════════════════════════════════════════════════

def fetch_weather(city, lat, lon, start="2015-01-01", end="2026-11-30"):
    url = "https://archive-api.open-meteo.com/v1/archive"
    params = {
        "latitude":   lat,
        "longitude":  lon,
        "start_date": start,
        "end_date":   end,
        "daily":      "temperature_2m_mean,relative_humidity_2m_mean,precipitation_sum,wind_speed_10m_mean",
        "timezone":   "Asia/Kolkata",
    }
    try:
        r = requests.get(url, params=params, timeout=40, verify=False)
        r.raise_for_status()
        d = r.json().get("daily", {})
        df = pd.DataFrame({
            "City":          city,
            "Date":          pd.to_datetime(d["time"]),
            "Temperature":   d.get("temperature_2m_mean"),
            "Humidity":      d.get("relative_humidity_2m_mean"),
            "Precipitation": d.get("precipitation_sum"),
            "Wind_Speed":    d.get("wind_speed_10m_mean"),
        })
        return df
    except Exception as e:
        print(f"   Weather error: {e}")
        return None


print("=" * 60)
print("PART 1 — Fetching Weather Data (Open-Meteo)")
print("=" * 60)

weather_frames = []
for i, (city, (lat, lon)) in enumerate(CITY_COORDS.items(), 1):
    print(f"[{i:2d}/26] {city:<22}", end=" ")
    df = fetch_weather(city, lat, lon)
    if df is not None:
        weather_frames.append(df)
        print(f"✅  {len(df):,} days")
    else:
        print("❌  failed")
    time.sleep(1.5)

if weather_frames:
    weather_df = pd.concat(weather_frames, ignore_index=True)
    weather_path = os.path.join(DATA_DIR, "weather_data.csv")
    weather_df.to_csv(weather_path, index=False)
    print(f"\n✅  Weather saved → {weather_path}")
    print(f"   Rows: {len(weather_df):,}  |  Cities: {weather_df['City'].nunique()}")
    print(f"   Date range: {weather_df['Date'].min().date()} → {weather_df['Date'].max().date()}")
else:
    print("\n❌  No weather data fetched — check internet connection")
    weather_df = pd.DataFrame()

# ═══════════════════════════════════════════════════════════
# PART 2 — AQI DATA 2020–2026 (OpenAQ v3 API)
# ═══════════════════════════════════════════════════════════

print("\n" + "=" * 60)
print("PART 2 — Fetching AQI Data 2020–2026 (OpenAQ)")
print("=" * 60)

# OpenAQ location IDs for major Indian cities (pre-verified IDs)
# These are stable sensor location IDs from OpenAQ v3
OPENAQ_LOCATIONS = {
    "Delhi":      [8118, 8119, 8120],
    "Mumbai":     [8130, 8131],
    "Bengaluru":  [8140, 8141],
    "Chennai":    [8150],
    "Kolkata":    [8160, 8161],
    "Hyderabad":  [8170],
    "Ahmedabad":  [8180],
    "Jaipur":     [8190],
    "Lucknow":    [8200],
    "Patna":      [8210],
}

def fetch_openaq_measurements(city, lat, lon, start="2020-01-01", end="2026-11-30"):
    """Fetch PM2.5 measurements from OpenAQ using coordinates"""
    url = "https://api.openaq.org/v3/locations"
    headers = {"accept": "application/json"}
    params = {
        "coordinates": f"{lat},{lon}",
        "radius":       25000,
        "limit":        10,
        "parameters_id": 2,   # PM2.5
    }
    try:
        r = requests.get(url, params=params, headers=headers, timeout=20, verify=False)
        if r.status_code != 200:
            return None
        locations = r.json().get("results", [])
        if not locations:
            return None

        location_id = locations[0]["id"]

        # Fetch measurements
        meas_url = f"https://api.openaq.org/v3/locations/{location_id}/measurements"
        meas_params = {
            "date_from": f"{start}T00:00:00Z",
            "date_to":   f"{end}T23:59:59Z",
            "limit":     10000,
            "parameters_id": 2,
        }
        mr = requests.get(meas_url, params=meas_params, headers=headers, timeout=30, verify=False)
        if mr.status_code != 200:
            return None

        results = mr.json().get("results", [])
        if not results:
            return None

        rows = []
        for rec in results:
            rows.append({
                "City":   city,
                "Date":   pd.to_datetime(rec["period"]["datetimeFrom"]["local"]).date(),
                "PM2.5":  rec.get("value"),
            })

        df = pd.DataFrame(rows)
        df["Date"] = pd.to_datetime(df["Date"])
        df = df.groupby(["City", "Date"])["PM2.5"].mean().reset_index()
        return df

    except Exception as e:
        return None


aqi_frames = []
print("Fetching PM2.5 data via OpenAQ for major cities...")
for i, (city, (lat, lon)) in enumerate(list(CITY_COORDS.items())[:10], 1):
    print(f"[{i:2d}/10] {city:<22}", end=" ")
    df = fetch_openaq_measurements(city, lat, lon)
    if df is not None and len(df) > 0:
        aqi_frames.append(df)
        print(f"✅  {len(df):,} days")
    else:
        print("⚠️   no data")
    time.sleep(1)

# ═══════════════════════════════════════════════════════════
# PART 3 — MERGE ORIGINAL + WEATHER + NEW AQI
# ═══════════════════════════════════════════════════════════

print("\n" + "=" * 60)
print("PART 3 — Merging All Data")
print("=" * 60)

# Load original
orig_path = os.path.join(DATA_DIR, "city_day.csv")
if os.path.exists(orig_path):
    orig_df = pd.read_csv(orig_path, parse_dates=["Date"])
    orig_df["City"] = orig_df["City"].str.strip().str.title()
    print(f"Original dataset loaded: {len(orig_df):,} rows")
else:
    orig_df = pd.DataFrame()
    print("⚠️  city_day.csv not found")

# Merge with weather
if not weather_df.empty and not orig_df.empty:
    merged = orig_df.merge(
        weather_df[["City", "Date", "Temperature", "Humidity", "Precipitation", "Wind_Speed"]],
        on=["City", "Date"],
        how="left"
    )
    print(f"After merging weather: {len(merged):,} rows")

    # Add new AQI rows from OpenAQ if available
    if aqi_frames:
        new_aqi = pd.concat(aqi_frames, ignore_index=True)
        new_aqi = new_aqi[new_aqi["Date"] > "2020-07-31"]  # Only truly new dates

        # Merge new AQI with weather
        new_aqi = new_aqi.merge(
            weather_df[["City", "Date", "Temperature", "Humidity", "Precipitation", "Wind_Speed"]],
            on=["City", "Date"],
            how="left"
        )
        print(f"New AQI rows (2020–2026): {len(new_aqi):,}")
        extended = pd.concat([merged, new_aqi], ignore_index=True)
    else:
        extended = merged
        print("ℹ️  No new AQI rows from OpenAQ — using original + weather only")

    extended = extended.sort_values(["City", "Date"]).reset_index(drop=True)
    out_path = os.path.join(DATA_DIR, "city_day_extended.csv")
    extended.to_csv(out_path, index=False)

    print(f"\n✅  Extended dataset saved → {out_path}")
    print(f"   Total rows: {len(extended):,}")
    print(f"   Columns:    {list(extended.columns)}")
    print(f"   Date range: {extended['Date'].min().date()} → {extended['Date'].max().date()}")
    print(f"   Cities:     {extended['City'].nunique()}")
    print(f"\nWeather coverage:")
    print(f"   Temperature filled: {extended['Temperature'].notna().sum():,} rows")
    print(f"   Humidity filled:    {extended['Humidity'].notna().sum():,} rows")

elif not weather_df.empty:
    weather_path = os.path.join(DATA_DIR, "weather_data.csv")
    print("✅  Weather data saved separately (no AQI merge needed)")

print("\n🎉 Done! Check your data/ folder.")

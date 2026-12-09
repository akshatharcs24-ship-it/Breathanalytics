import pandas as pd, requests, time, urllib3, os
urllib3.disable_warnings()

REMAINING = {
    "Jaipur":    (26.9124, 75.7873),
    "Jorapokhar":(23.7041, 86.4137),
    "Kochi":     (9.9312,  76.2673),
    "Kolkata":   (22.5726, 88.3639),
    "Lucknow":   (26.8467, 80.9462),
    "Mumbai":    (19.0760, 72.8777),
}

frames = []
for i, (city, (lat, lon)) in enumerate(REMAINING.items(), 1):
    print(f"[{i}/6] {city}...", end=" ", flush=True)
    time.sleep(12)
    try:
        r = requests.get(
            "https://archive-api.open-meteo.com/v1/archive",
            params={
                "latitude": lat, "longitude": lon,
                "start_date": "2015-01-01", "end_date": "2026-11-30",
                "daily": "temperature_2m_mean,relative_humidity_2m_mean,precipitation_sum,wind_speed_10m_mean",
                "timezone": "Asia/Kolkata"
            }, timeout=40, verify=False)
        r.raise_for_status()
        d = r.json()["daily"]
        df = pd.DataFrame({
            "City": city, "Date": pd.to_datetime(d["time"]),
            "Temperature": d["temperature_2m_mean"],
            "Humidity": d["relative_humidity_2m_mean"],
            "Precipitation": d["precipitation_sum"],
            "Wind_Speed": d["wind_speed_10m_mean"],
        })
        frames.append(df)
        print(f"OK {len(df)} days")
    except Exception as e:
        print(f"FAIL {e}")

if frames:
    existing = pd.read_csv("data/weather_data.csv", parse_dates=["Date"])
    combined = pd.concat([existing] + frames, ignore_index=True)
    combined = combined.sort_values(["City", "Date"]).reset_index(drop=True)
    combined.to_csv("data/weather_data.csv", index=False)
    n_cities = combined["City"].nunique()
    print(f"\nweather_data.csv updated: {n_cities}/26 cities, {len(combined):,} rows")

    # Re-merge into full dataset
    full = pd.read_csv("data/city_day_full.csv", parse_dates=["Date"])
    for c in ["Temperature", "Humidity", "Precipitation", "Wind_Speed"]:
        if c in full.columns:
            full = full.drop(columns=[c])
    full = full.merge(
        combined[["City", "Date", "Temperature", "Humidity", "Precipitation", "Wind_Speed"]],
        on=["City", "Date"], how="left"
    )
    full.to_csv("data/city_day_full.csv", index=False)
    n_temp = full["Temperature"].notna().sum()
    print(f"city_day_full.csv updated: {n_temp:,} rows with temperature data")
else:
    print("No data fetched")

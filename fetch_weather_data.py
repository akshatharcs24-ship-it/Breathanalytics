"""
Fetch historical weather data for 26 Indian cities (2015-2020)
Using Open-Meteo free API - no key needed
"""
import pandas as pd
import requests
import time
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
from datetime import datetime, timedelta

# City coordinates from data_loader.py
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

def fetch_weather_for_city(city, lat, lon, start_date, end_date):
    """Fetch daily weather from Open-Meteo API"""
    url = "https://archive-api.open-meteo.com/v1/archive"
    params = {
        "latitude": lat,
        "longitude": lon,
        "start_date": start_date,
        "end_date": end_date,
        "daily": "temperature_2m_mean,relative_humidity_2m_mean,precipitation_sum,wind_speed_10m_mean",
        "timezone": "Asia/Kolkata"
    }
    
    try:
        response = requests.get(url, params=params, timeout=30, verify=False)
        response.raise_for_status()
        data = response.json()
        
        if "daily" not in data:
            print(f"⚠️  No data for {city}")
            return None
        
        df = pd.DataFrame({
            "City": city,
            "Date": pd.to_datetime(data["daily"]["time"]),
            "Temperature": data["daily"]["temperature_2m_mean"],
            "Humidity": data["daily"]["relative_humidity_2m_mean"],
            "Precipitation": data["daily"]["precipitation_sum"],
            "Wind_Speed": data["daily"]["wind_speed_10m_mean"],
        })
        
        return df
    
    except Exception as e:
        print(f"❌ Error fetching {city}: {e}")
        return None


# Fetch data for all cities
print("🌦️  Fetching weather data for 26 cities (2015-2020)...")
print("This will take 2-3 minutes...\n")

all_weather = []
start_date = "2015-01-01"
end_date = "2020-07-31"

for i, (city, (lat, lon)) in enumerate(CITY_COORDS.items(), 1):
    print(f"[{i}/26] Fetching {city}...", end=" ")
    df = fetch_weather_for_city(city, lat, lon, start_date, end_date)
    
    if df is not None:
        all_weather.append(df)
        print(f"✅ {len(df)} days")
    else:
        print("❌ Failed")
    
    time.sleep(0.5)  # Be nice to the API

# Combine all cities
if all_weather:
    weather_df = pd.concat(all_weather, ignore_index=True)
    
    # Save to CSV
    output_path = "data/weather_data.csv"
    weather_df.to_csv(output_path, index=False)
    
    print(f"\n✅ Weather data saved to {output_path}")
    print(f"   Total rows: {len(weather_df):,}")
    print(f"   Columns: {list(weather_df.columns)}")
    print(f"   Date range: {weather_df['Date'].min()} to {weather_df['Date'].max()}")
    print(f"   Cities: {weather_df['City'].nunique()}")
    
    # Preview
    print("\nPreview:")
    print(weather_df.head(10))
else:
    print("\n❌ No weather data was fetched. Check your internet connection.")

"""
BreathAnalytics — Synthetic Messy Dataset Generator
=====================================================
Creates city_day_messy.csv from a copy of city_day.csv.
The original file is NEVER modified.

Errors introduced:
  1. Missing values       — 8% of PM2.5, NO2, CO set to NaN
  2. Duplicate rows       — 300 random rows duplicated
  3. Incorrect date format— ~2% dates changed to DD-MM-YYYY or invalid
  4. Negative values      — AQI and PM2.5 set to -99 in ~2% rows
  5. Extreme outliers     — PM2.5 set to 9999 in ~1% rows
  6. Inconsistent cities  — City names randomly upper/lower cased
  7. Invalid AQI values   — AQI set to 999 in ~1% rows
  8. Mixed data types     — AQI column partially set to string 'N/A'
  9. Decimal/unit errors  — CO multiplied by 1000 in ~1% rows
"""

import pandas as pd
import numpy as np
import os

SEED = 42
np.random.seed(SEED)

DATA_DIR  = os.path.join(os.path.dirname(__file__), "data")
INPUT     = os.path.join(DATA_DIR, "city_day.csv")
OUTPUT    = os.path.join(DATA_DIR, "city_day_messy.csv")

print("Loading original dataset...")
df_orig = pd.read_csv(INPUT)
print(f"Original: {df_orig.shape[0]:,} rows × {df_orig.shape[1]} columns")

# Work on a copy — NEVER touch the original
df = df_orig.copy()

total = len(df)

# ── Error 1: Missing Values ───────────────────────────────────────────────────
print("\nInjecting Error 1: Missing values...")
for col in ["PM2.5", "NO2", "CO"]:
    if col in df.columns:
        idx = df.sample(frac=0.08, random_state=SEED).index
        df.loc[idx, col] = np.nan
        print(f"  {col}: {len(idx)} values → NaN")

# ── Error 2: Duplicate Rows ───────────────────────────────────────────────────
print("\nInjecting Error 2: Duplicate rows...")
dup_rows = df.sample(300, random_state=SEED)
df = pd.concat([df, dup_rows], ignore_index=True)
df = df.sample(frac=1, random_state=SEED).reset_index(drop=True)
print(f"  300 rows duplicated. Total rows now: {len(df):,}")

# ── Error 3: Incorrect Date Formats ──────────────────────────────────────────
print("\nInjecting Error 3: Incorrect date formats...")
bad_date_idx = df.sample(frac=0.02, random_state=SEED).index
# Convert some to DD-MM-YYYY
df.loc[bad_date_idx[:len(bad_date_idx)//2], "Date"] = "32-13-2019"  # invalid
df.loc[bad_date_idx[len(bad_date_idx)//2:], "Date"] = df.loc[
    bad_date_idx[len(bad_date_idx)//2:], "Date"
].apply(lambda x: "-".join(str(x).split("-")[::-1]) if isinstance(x, str) and len(str(x)) == 10 else x)
print(f"  {len(bad_date_idx)} dates corrupted")

# ── Error 4: Negative Pollutant Values ───────────────────────────────────────
print("\nInjecting Error 4: Negative values...")
neg_idx_aqi  = df.sample(frac=0.02, random_state=SEED).index
neg_idx_pm25 = df.sample(frac=0.02, random_state=SEED+1).index
df.loc[neg_idx_aqi,  "AQI"]   = -99
df.loc[neg_idx_pm25, "PM2.5"] = -99
print(f"  {len(neg_idx_aqi)} AQI values → -99")
print(f"  {len(neg_idx_pm25)} PM2.5 values → -99")

# ── Error 5: Extreme Outliers ─────────────────────────────────────────────────
print("\nInjecting Error 5: Extreme outliers...")
out_idx = df.sample(frac=0.01, random_state=SEED+2).index
df.loc[out_idx, "PM2.5"] = 9999
print(f"  {len(out_idx)} PM2.5 values → 9999 (extreme spike)")

# ── Error 6: Inconsistent City Names ─────────────────────────────────────────
print("\nInjecting Error 6: Inconsistent city names...")
upper_idx = df.sample(frac=0.03, random_state=SEED+3).index
lower_idx = df.sample(frac=0.03, random_state=SEED+4).index
df.loc[upper_idx, "City"] = df.loc[upper_idx, "City"].str.upper()
df.loc[lower_idx, "City"] = df.loc[lower_idx, "City"].str.lower()
print(f"  {len(upper_idx)} cities → UPPERCASE")
print(f"  {len(lower_idx)} cities → lowercase")

# ── Error 7: Invalid AQI Values ──────────────────────────────────────────────
print("\nInjecting Error 7: Invalid AQI values (999)...")
invalid_idx = df.sample(frac=0.01, random_state=SEED+5).index
df.loc[invalid_idx, "AQI"] = 999
print(f"  {len(invalid_idx)} AQI values → 999 (outside valid 0-500 range)")

# ── Error 8: Mixed Data Types (string in numeric column) ─────────────────────
print("\nInjecting Error 8: Mixed data types...")
str_idx = df.sample(frac=0.015, random_state=SEED+6).index
df["AQI"] = df["AQI"].astype(object)
df.loc[str_idx, "AQI"] = "N/A"
print(f"  {len(str_idx)} AQI values → string 'N/A'")

# ── Error 9: Decimal/Unit Errors ─────────────────────────────────────────────
print("\nInjecting Error 9: Unit errors in CO column...")
if "CO" in df.columns:
    unit_idx = df.sample(frac=0.01, random_state=SEED+7).index
    df.loc[unit_idx, "CO"] = pd.to_numeric(df.loc[unit_idx, "CO"], errors="coerce") * 1000
    print(f"  {len(unit_idx)} CO values multiplied × 1000 (mg → µg error)")

# ── Save messy file ───────────────────────────────────────────────────────────
df.to_csv(OUTPUT, index=False)

# ── Summary ───────────────────────────────────────────────────────────────────
print("\n" + "="*55)
print("MESSY DATASET SUMMARY")
print("="*55)
print(f"Output file:     {OUTPUT}")
print(f"Original rows:   {total:,}")
print(f"Messy rows:      {len(df):,}  (+300 duplicates)")
print(f"Columns:         {df.shape[1]}")
print(f"\nErrors injected:")
print(f"  1. Missing values     — PM2.5, NO2, CO (~8% each)")
print(f"  2. Duplicate rows     — 300 rows")
print(f"  3. Bad date formats   — ~2% rows")
print(f"  4. Negative values    — AQI & PM2.5 (~2% each)")
print(f"  5. Extreme outliers   — PM2.5=9999 (~1% rows)")
print(f"  6. Inconsistent cities— UPPER/lower (~6% rows)")
print(f"  7. Invalid AQI        — AQI=999 (~1% rows)")
print(f"  8. Mixed data types   — 'N/A' string in AQI (~1.5%)")
print(f"  9. Unit errors        — CO × 1000 (~1% rows)")
print(f"\nMissing value count in messy file:")
messy_check = pd.read_csv(OUTPUT)
print(messy_check.isnull().sum()[messy_check.isnull().sum() > 0].to_string())
print("\n✅ city_day_messy.csv created successfully!")
print("   Original city_day.csv is UNCHANGED.")

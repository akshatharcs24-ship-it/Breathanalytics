"""
Page 8 — AQI Forecast (Random Forest)
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from utils.data_loader import load_data, get_cities, POLLUTANTS
from utils.theme import apply_theme, render_sidebar_brand, render_page_banner, style_plotly

st.set_page_config(page_title="AQI Forecast · BreathAnalytics", page_icon="🤖", layout="wide")
apply_theme()

df = load_data()
cities = get_cities(df)

with st.sidebar:
    render_sidebar_brand("ML Forecasting")
    city = st.selectbox("City", cities, index=cities.index("Delhi") if "Delhi" in cities else 0)
    n_days = st.slider("Forecast horizon (days)", 7, 60, 30)

render_page_banner(
    "🤖 AQI Forecast (Random Forest)",
    f"Lag-feature Random Forest regressor trained on historical CPCB readings for {city} with feature-importance attribution.",
    badge="Illustrative ML Extension",
)

try:
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.metrics import mean_absolute_error, r2_score
except ImportError:
    st.error(
        "`scikit-learn` is not installed in the active Python environment. "
        "Run `pip install -r requirements.txt` to enable the ML Forecast page."
    )
    st.stop()

city_df = df[df["City"] == city].sort_values("Date").copy()

# ── Feature engineering ───────────────────────────────────────────────────────
feat_cols = [p for p in POLLUTANTS if p in city_df.columns]
city_df = city_df.dropna(subset=["AQI"] + feat_cols)
city_df["day_of_year"] = city_df["Date"].dt.dayofyear
city_df["day_of_week"] = city_df["Date"].dt.dayofweek
city_df["AQI_lag1"] = city_df["AQI"].shift(1)
city_df["AQI_lag7"] = city_df["AQI"].shift(7)
city_df["AQI_roll7"] = city_df["AQI"].rolling(7).mean()
city_df = city_df.dropna()

X_cols = feat_cols + ["day_of_year", "day_of_week", "AQI_lag1", "AQI_lag7", "AQI_roll7"]
X = city_df[X_cols]
y = city_df["AQI"]

if len(X) < 50:
    st.warning("Not enough data to train a model for this city.")
    st.stop()

split = int(len(X) * 0.8)
X_train, X_test = X.iloc[:split], X.iloc[split:]
y_train, y_test = y.iloc[:split], y.iloc[split:]

with st.spinner("Training Random Forest model..."):
    model = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
    model.fit(X_train, y_train)

y_pred = model.predict(X_test)
mae = mean_absolute_error(y_test, y_pred)
r2 = r2_score(y_test, y_pred)

# ── Metrics ───────────────────────────────────────────────────────────────────
c1, c2, c3 = st.columns(3)
c1.metric("MAE (Mean Abs Error)", f"{mae:.2f}")
c2.metric("R² Score", f"{r2:.3f}")
c3.metric("Training samples", f"{split:,}")

# ── Actual vs Predicted ───────────────────────────────────────────────────────
test_dates = city_df["Date"].iloc[split:]
fig = go.Figure()
fig.add_trace(go.Scatter(x=test_dates, y=y_test, mode="lines", name="Actual", line=dict(color="#34d399", width=2)))
fig.add_trace(go.Scatter(x=test_dates, y=y_pred, mode="lines", name="Predicted", line=dict(color="#fb923c", dash="dash", width=2)))
fig.update_layout(title=f"Actual vs Predicted AQI — {city}", hovermode="x unified")
st.plotly_chart(style_plotly(fig), use_container_width=True)

# ── Feature importance ────────────────────────────────────────────────────────
st.markdown("---")
st.subheader("🔍 Feature Importance")
importance = pd.DataFrame({"Feature": X_cols, "Importance": model.feature_importances_}).sort_values("Importance", ascending=False)
fig2 = go.Figure(
    go.Bar(
        x=importance["Importance"],
        y=importance["Feature"],
        orientation="h",
        marker_color="#34d399",
    )
)
fig2.update_layout(yaxis=dict(autorange="reversed"), title="Which features drive AQI prediction?")
st.plotly_chart(style_plotly(fig2), use_container_width=True)

# ── Naive future forecast ─────────────────────────────────────────────────────
st.markdown("---")
st.subheader(f"📅 {n_days}-Day AQI Forecast")
st.caption("Forecast uses last known pollutant values and rolling AQI statistics.")

last_row = city_df.iloc[-1].copy()
future_rows = []
aqi_window = list(city_df["AQI"].tail(7))

for i in range(1, n_days + 1):
    future_date = last_row["Date"] + pd.Timedelta(days=i)
    lag1 = aqi_window[-1]
    lag7 = aqi_window[-7] if len(aqi_window) >= 7 else np.mean(aqi_window)
    roll7 = np.mean(aqi_window[-7:])
    feat = {col: last_row[col] for col in feat_cols}
    feat.update(
        {
            "day_of_year": future_date.dayofyear,
            "day_of_week": future_date.dayofweek,
            "AQI_lag1": lag1,
            "AQI_lag7": lag7,
            "AQI_roll7": roll7,
        }
    )
    pred = model.predict(pd.DataFrame([feat]))[0]
    future_rows.append({"Date": future_date, "Forecast AQI": round(pred, 1)})
    aqi_window.append(pred)

future_df = pd.DataFrame(future_rows)

fig3 = go.Figure()
fig3.add_trace(
    go.Scatter(
        x=city_df["Date"].tail(60),
        y=city_df["AQI"].tail(60),
        mode="lines",
        name="Historical",
        line=dict(color="#34d399", width=2),
    )
)
fig3.add_trace(
    go.Scatter(
        x=future_df["Date"],
        y=future_df["Forecast AQI"],
        mode="lines+markers",
        name="Forecast",
        line=dict(color="#fb923c", dash="dot", width=2.5),
        marker_size=5,
    )
)
fig3.update_layout(title=f"{n_days}-Day AQI Forecast — {city}", hovermode="x unified")
st.plotly_chart(style_plotly(fig3), use_container_width=True)

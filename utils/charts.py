"""
charts.py
Reusable Plotly chart functions for BreathAnalytics.
"""

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from utils.data_loader import AQI_COLORS
from utils.theme import style_plotly

TEMPLATE = "plotly_dark"
GREEN    = "#1a4731"
ACCENT   = "#34d399"

# ── AQI colour scale ──────────────────────────────────────────────────────────
AQI_SCALE = [
    [0.0,   "#00b050"],
    [0.2,   "#92d050"],
    [0.4,   "#ffff00"],
    [0.6,   "#ff9900"],
    [0.8,   "#ff0000"],
    [1.0,   "#c00000"],
]


def aqi_color(val):
    """Return hex colour for a numeric AQI value."""
    if val <= 50:   return "#00b050"
    if val <= 100:  return "#92d050"
    if val <= 200:  return "#ff9900"
    if val <= 300:  return "#ff0000"
    if val <= 400:  return "#c00000"
    return "#7b0000"


# ── 1. AQI trend line ─────────────────────────────────────────────────────────
def line_aqi_trend(df: pd.DataFrame, city: str, freq: str = "ME") -> go.Figure:
    freq_normalized = {"M": "ME", "Y": "YE"}.get(freq, freq)
    d = df[df["City"] == city].set_index("Date")["AQI"].resample(freq_normalized).mean().reset_index()
    d.columns = ["Date", "AQI"]
    fig = px.line(
        d, x="Date", y="AQI",
        title=f"AQI Trend — {city}",
        template=TEMPLATE,
        color_discrete_sequence=[ACCENT],
    )
    fig.update_traces(line_width=2.5, fill="tozeroy", fillcolor="rgba(52, 211, 153, 0.10)")
    fig.update_layout(hovermode="x unified")
    return style_plotly(fig)


# ── 2. Month × Year heatmap ───────────────────────────────────────────────────
def heatmap_month_year(df: pd.DataFrame, city: str) -> go.Figure:
    d = df[df["City"] == city].groupby(["Year", "Month_Name"])["AQI"].mean().reset_index()
    pivot = d.pivot(index="Year", columns="Month_Name", values="AQI")
    month_order = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
    pivot = pivot.reindex(columns=[m for m in month_order if m in pivot.columns])

    fig = go.Figure(go.Heatmap(
        z=pivot.values,
        x=pivot.columns.tolist(),
        y=pivot.index.tolist(),
        colorscale=AQI_SCALE,
        colorbar=dict(title="AQI"),
        hovertemplate="Year: %{y}<br>Month: %{x}<br>Avg AQI: %{z:.1f}<extra></extra>",
    ))
    fig.update_layout(
        title=f"Monthly AQI Heatmap — {city}",
        template=TEMPLATE,
        xaxis_title="Month",
        yaxis_title="Year",
    )
    return style_plotly(fig)


# ── 3. Box plot by city ───────────────────────────────────────────────────────
def boxplot_cities(df: pd.DataFrame, cities: list) -> go.Figure:
    d = df[df["City"].isin(cities)]
    fig = px.box(
        d, x="City", y="AQI", color="City",
        title="AQI Distribution by City",
        template=TEMPLATE,
        points="outliers",
    )
    fig.update_layout(showlegend=False)
    return style_plotly(fig)


# ── 4. Ranked bar chart ───────────────────────────────────────────────────────
def bar_ranked_cities(df: pd.DataFrame, top_n: int = 15) -> go.Figure:
    ranked = (
        df.groupby("City")["AQI"]
        .mean()
        .sort_values(ascending=False)
        .head(top_n)
        .reset_index()
    )
    ranked.columns = ["City", "Avg AQI"]
    ranked["Color"] = ranked["Avg AQI"].apply(aqi_color)

    fig = go.Figure(go.Bar(
        x=ranked["Avg AQI"],
        y=ranked["City"],
        orientation="h",
        marker_color=ranked["Color"],
        hovertemplate="%{y}: %{x:.1f}<extra></extra>",
    ))
    fig.update_layout(
        title=f"Top {top_n} Most Polluted Cities (avg AQI)",
        template=TEMPLATE,
        yaxis=dict(autorange="reversed"),
        xaxis_title="Average AQI",
    )
    return style_plotly(fig)


# ── 5. Correlation heatmap ────────────────────────────────────────────────────
def heatmap_correlation(df: pd.DataFrame, city: str, pollutants: list) -> go.Figure:
    cols = [p for p in pollutants if p in df.columns] + ["AQI"]
    d = df[df["City"] == city][cols].dropna()
    corr = d.corr()

    fig = go.Figure(go.Heatmap(
        z=corr.values,
        x=corr.columns.tolist(),
        y=corr.index.tolist(),
        colorscale="RdYlGn",
        zmid=0,
        text=corr.round(2).values,
        texttemplate="%{text}",
        hovertemplate="%{y} vs %{x}: %{z:.2f}<extra></extra>",
    ))
    fig.update_layout(
        title=f"Pollutant Correlation — {city}",
        template=TEMPLATE,
    )
    return style_plotly(fig)


# ── 6. AQI category donut chart ───────────────────────────────────────────────
def donut_aqi_category(df: pd.DataFrame, city: str) -> go.Figure:
    if "AQI_Bucket" not in df.columns:
        return go.Figure()
    d = df[df["City"] == city]["AQI_Bucket"].value_counts().reset_index()
    d.columns = ["Category", "Days"]
    color_map = [AQI_COLORS.get(c, "#888") for c in d["Category"]]

    fig = go.Figure(go.Pie(
        labels=d["Category"],
        values=d["Days"],
        hole=0.5,
        marker_colors=color_map,
        hovertemplate="%{label}: %{value} days (%{percent})<extra></extra>",
    ))
    fig.update_layout(
        title=f"AQI Category Split — {city}",
        template=TEMPLATE,
    )
    return style_plotly(fig)


# ── 7. Year-on-year grouped bar ───────────────────────────────────────────────
def bar_yearly_comparison(df: pd.DataFrame, cities: list) -> go.Figure:
    d = df[df["City"].isin(cities)].groupby(["City", "Year"])["AQI"].mean().reset_index()
    fig = px.bar(
        d, x="Year", y="AQI", color="City", barmode="group",
        title="Year-wise Average AQI Comparison",
        template=TEMPLATE,
    )
    return style_plotly(fig)


# ── 8. Pollutant trend line ───────────────────────────────────────────────────
def line_pollutant(df: pd.DataFrame, city: str, pollutant: str) -> go.Figure:
    d = (
        df[df["City"] == city]
        .set_index("Date")[[pollutant]]
        .resample("ME").mean()
        .reset_index()
    )
    fig = px.line(
        d, x="Date", y=pollutant,
        title=f"{pollutant} Trend — {city}",
        template=TEMPLATE,
        color_discrete_sequence=["#fb923c"],
    )
    fig.update_traces(line_width=2.5, fill="tozeroy", fillcolor="rgba(251, 146, 60, 0.10)")
    fig.update_layout(hovermode="x unified")
    return style_plotly(fig)


# ── 9. Seasonal bar chart ─────────────────────────────────────────────────────
def bar_seasonal(df: pd.DataFrame, cities: list = None) -> go.Figure:
    d = df.copy()
    if cities:
        d = d[d["City"].isin(cities)]
    agg = d.groupby("Season")["AQI"].mean().reindex(
        ["Winter", "Summer", "Monsoon", "Post-Monsoon"]
    ).reset_index()
    fig = px.bar(
        agg, x="Season", y="AQI",
        title="Average AQI by Season",
        template=TEMPLATE,
        color="AQI",
        color_continuous_scale=AQI_SCALE,
    )
    fig.update_layout(coloraxis_showscale=False)
    return style_plotly(fig)


# ── 10. Hotspot heatmap (city × month) ───────────────────────────────────────
def heatmap_hotspot(df: pd.DataFrame, top_n: int = 15) -> go.Figure:
    top_cities = (
        df.groupby("City")["AQI"].mean()
        .nlargest(top_n).index.tolist()
    )
    d = df[df["City"].isin(top_cities)]
    pivot = d.pivot_table(index="City", columns="Month_Name", values="AQI", aggfunc="mean")
    month_order = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
    pivot = pivot.reindex(columns=[m for m in month_order if m in pivot.columns])

    fig = go.Figure(go.Heatmap(
        z=pivot.values,
        x=pivot.columns.tolist(),
        y=pivot.index.tolist(),
        colorscale=AQI_SCALE,
        colorbar=dict(title="Avg AQI"),
        hovertemplate="City: %{y}<br>Month: %{x}<br>Avg AQI: %{z:.1f}<extra></extra>",
    ))
    fig.update_layout(
        title=f"Hotspot Map — Top {top_n} Polluted Cities",
        template=TEMPLATE,
    )
    return style_plotly(fig, height=500)


# ── 11. COVID lockdown comparison ─────────────────────────────────────────────
def line_lockdown_compare(df: pd.DataFrame, city: str) -> go.Figure:
    d = df[df["City"] == city].copy()
    pre  = d[(d["Year"] == 2019) & (d["Month"].between(3, 6))].groupby("Month")["AQI"].mean()
    lock = d[(d["Year"] == 2020) & (d["Month"].between(3, 6))].groupby("Month")["AQI"].mean()

    months = ["Mar", "Apr", "May", "Jun"]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=months, y=pre.reindex([3, 4, 5, 6]).values,  mode="lines+markers", name="2019 (pre-lockdown)", line=dict(color="#f87171", width=2.5)))
    fig.add_trace(go.Scatter(x=months, y=lock.reindex([3, 4, 5, 6]).values, mode="lines+markers", name="2020 (lockdown)",     line=dict(color="#34d399", width=2.5)))
    fig.update_layout(
        title=f"Lockdown AQI Impact — {city}",
        template=TEMPLATE,
        hovermode="x unified",
        xaxis_title="Month",
        yaxis_title="Avg AQI",
    )
    return style_plotly(fig)

# 🌿 BreathAnalytics

**Exploring and visualizing air quality trends in Indian cities**

Data Exploration and Visualization Project  
B.M.S. College of Engineering · Department of CSE

**Team:** Ananya M K · Meena T A · Akshatha R  
**Guide:** Dr Chaitra R

---

## Setup

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Download the dataset
- Go to: https://www.kaggle.com/datasets/rohanrao/air-quality-data-in-india
- Download and extract `city_day.csv`
- Place it in the `data/` folder

### 3. Run the app
```bash
streamlit run app.py
```

---

## Pages

| Page | Description |
|---|---|
| 🏠 Home | Map, KPI cards, best & worst cities |
| 📊 City Explorer | Per-city AQI trend, heatmap, donut chart |
| 🏙️ City Comparison | Box plots, rankings, year-wise comparison |
| 🔬 Pollutant Analysis | Correlation heatmap, pollutant trends by season |
| 🌡️ Seasonal Trends | Month/season patterns across cities |
| 🔥 Hotspot Finder | Cities with most dangerous air quality days |
| 🦠 COVID Impact | Lockdown vs pre-lockdown AQI comparison |
| 🤖 AQI Forecast | Random Forest model (optional extension) |
| 📝 Survey Insights | Analysis of field survey responses & CPCB comparison |

---

## Tech Stack
- Python · Pandas · NumPy
- Plotly Express · Seaborn · Matplotlib
- Streamlit
- Scikit-learn (forecast page)

---

## Dataset
CPCB daily air quality readings (2015–2020) via Kaggle  
Variables: PM2.5, PM10, NO, NO2, NOx, NH3, CO, SO2, O3, Benzene, Toluene, Xylene, AQI, AQI_Bucket

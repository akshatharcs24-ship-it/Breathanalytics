"""
BreathAnalytics — Simple Workflow PPT
Run: python generate_workflow_ppt.py
Output: BreathAnalytics_Workflow.pptx
"""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

# ── Colors ────────────────────────────────────────────────────────────────────
DARK_BG     = RGBColor(0x0E, 0x11, 0x17)
DARK_GREEN  = RGBColor(0x1B, 0x5E, 0x20)
MID_GREEN   = RGBColor(0x2E, 0x7D, 0x32)
ACCENT      = RGBColor(0x4C, 0xAF, 0x50)
LIGHT_GREEN = RGBColor(0x81, 0xC7, 0x84)
WHITE       = RGBColor(0xFF, 0xFF, 0xFF)
GREY        = RGBColor(0xB0, 0xBE, 0xC5)
YELLOW      = RGBColor(0xFF, 0xD6, 0x00)
CARD_BG     = RGBColor(0x12, 0x24, 0x12)
BORDER      = RGBColor(0x43, 0xA0, 0x47)

W = Inches(13.33)
H = Inches(7.5)

prs = Presentation()
prs.slide_width  = W
prs.slide_height = H
BLANK = prs.slide_layouts[6]

# ── Helpers ───────────────────────────────────────────────────────────────────
def bg(sl, color=DARK_BG):
    s = sl.shapes.add_shape(1, 0, 0, W, H)
    s.fill.solid(); s.fill.fore_color.rgb = color
    s.line.fill.background()

def rect(sl, l, t, w, h, color):
    s = sl.shapes.add_shape(1, l, t, w, h)
    s.fill.solid(); s.fill.fore_color.rgb = color
    s.line.fill.background()
    return s

def border_rect(sl, l, t, w, h, border_color, fill_color=CARD_BG):
    s = sl.shapes.add_shape(1, l, t, w, h)
    s.fill.solid(); s.fill.fore_color.rgb = fill_color
    s.line.color.rgb = border_color; s.line.width = Pt(1.2)
    return s

def txt(sl, text, l, t, w, h, size=14, bold=False, color=WHITE,
        align=PP_ALIGN.LEFT, italic=False):
    tb = sl.shapes.add_textbox(l, t, w, h)
    tf = tb.text_frame; tf.word_wrap = True
    p  = tf.paragraphs[0]; p.alignment = align
    r  = p.add_run(); r.text = text
    r.font.size = Pt(size); r.font.bold = bold
    r.font.italic = italic; r.font.color.rgb = color
    r.font.name = "Calibri"
    return tb

def header(sl, title, subtitle=None):
    rect(sl, 0, 0, W, Inches(1.0), DARK_GREEN)
    rect(sl, 0, Inches(1.0), W, Inches(0.05), ACCENT)
    txt(sl, title, Inches(0.4), Inches(0.1), Inches(12.5), Inches(0.7),
        size=26, bold=True, color=WHITE)
    if subtitle:
        txt(sl, subtitle, Inches(0.4), Inches(0.72), Inches(10), Inches(0.3),
            size=12, color=LIGHT_GREEN)

def footer(sl, n, total):
    rect(sl, 0, Inches(7.1), W, Inches(0.4), DARK_GREEN)
    txt(sl, "BreathAnalytics  |  BMSCE · CSE  |  Ananya M K · Meena T A · Akshatha R",
        Inches(0.3), Inches(7.12), Inches(10), Inches(0.3),
        size=9, color=GREY)
    txt(sl, f"{n}/{total}", Inches(12.3), Inches(7.12), Inches(0.8), Inches(0.3),
        size=9, color=GREY, align=PP_ALIGN.RIGHT)

TOTAL = 8

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 1 — TITLE
# ══════════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
bg(sl)
rect(sl, 0, 0, W, Inches(0.5), DARK_GREEN)
rect(sl, 0, Inches(0.5), W, Inches(0.04), ACCENT)

txt(sl, "🌿", Inches(5.9), Inches(0.9), Inches(1.5), Inches(1.5), size=64, align=PP_ALIGN.CENTER)
txt(sl, "BreathAnalytics",
    Inches(0.5), Inches(2.4), Inches(12.3), Inches(1.0),
    size=52, bold=True, color=ACCENT, align=PP_ALIGN.CENTER)
txt(sl, "Air Quality Data Analysis and Visualization across Indian Cities",
    Inches(0.5), Inches(3.4), Inches(12.3), Inches(0.6),
    size=20, color=LIGHT_GREEN, align=PP_ALIGN.CENTER)

rect(sl, Inches(4.0), Inches(4.1), Inches(5.3), Inches(0.03), ACCENT)

txt(sl, "Project Workflow Overview",
    Inches(0.5), Inches(4.2), Inches(12.3), Inches(0.45),
    size=15, color=GREY, align=PP_ALIGN.CENTER)
txt(sl, "BMSCE  ·  Dept. of CSE  ·  2024–25",
    Inches(0.5), Inches(4.72), Inches(12.3), Inches(0.4),
    size=13, color=GREY, align=PP_ALIGN.CENTER)
txt(sl, "Team: Ananya M K  ·  Meena T A  ·  Akshatha R     |     Guide: Dr Chaitra R",
    Inches(0.5), Inches(5.2), Inches(12.3), Inches(0.4),
    size=13, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

footer(sl, 1, TOTAL)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 2 — FULL WORKFLOW PIPELINE (single slide overview)
# ══════════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
bg(sl)
header(sl, "🔄  Project Workflow", "End-to-end pipeline from raw data to dashboard")
footer(sl, 2, TOTAL)

steps = [
    ("1", "Raw Data",        "🗂️", "city_day.csv\nfrom CPCB/Kaggle\n29K rows · 16 cols"),
    ("2", "Data\nUnderstand","🧠", "Shape · dtypes\nnull counts · stats\ndistributions"),
    ("3", "Data\nCleaning",  "🧹", "Drop nulls\nFix dates\nStandardise cities"),
    ("4", "Preprocess\ning", "⚙️",  "Season · Year\nLockdown flag\nFeature engineering"),
    ("5", "EDA",             "📊", "Correlations\nTrends · Outliers\nCity comparisons"),
    ("6", "Visuali\nsation", "📈", "11 chart types\nInteractive plots\nInsights written"),
    ("7", "Dashboard",       "🖥️", "9-page Streamlit\nFilters · Maps\nSurvey module"),
]

box_w = Inches(1.62)
box_h = Inches(4.2)
gap   = Inches(0.1)
start_l = Inches(0.28)
top   = Inches(1.3)

for i, (num, label, icon, detail) in enumerate(steps):
    l = start_l + i * (box_w + gap)
    # Card
    border_rect(sl, l, top, box_w, box_h, ACCENT)
    # Number badge
    rect(sl, l, top, box_w, Inches(0.42), MID_GREEN)
    txt(sl, f"STEP {num}", l, top + Inches(0.04),
        box_w, Inches(0.36), size=11, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    # Icon
    txt(sl, icon, l, top + Inches(0.5), box_w, Inches(0.7),
        size=28, align=PP_ALIGN.CENTER)
    # Title
    txt(sl, label, l, top + Inches(1.22), box_w, Inches(0.7),
        size=13, bold=True, color=ACCENT, align=PP_ALIGN.CENTER)
    # Detail
    txt(sl, detail, l + Inches(0.08), top + Inches(1.95),
        box_w - Inches(0.16), Inches(2.1),
        size=11, color=GREY, align=PP_ALIGN.CENTER)
    # Arrow between steps
    if i < len(steps) - 1:
        ax = l + box_w + Inches(0.01)
        ay = top + Inches(2.0)
        txt(sl, "▶", ax, ay, gap + Inches(0.05), Inches(0.3),
            size=12, color=ACCENT, align=PP_ALIGN.CENTER)

# Bottom result bar
rect(sl, Inches(0.28), Inches(5.65), Inches(12.75), Inches(0.72), MID_GREEN)
brd = sl.shapes.add_shape(1, Inches(0.28), Inches(5.65), Inches(12.75), Inches(0.72))
brd.fill.background(); brd.line.color.rgb = ACCENT; brd.line.width = Pt(1.2)
txt(sl, "✅  Output: Interactive BreathAnalytics Dashboard  +  Air Quality Awareness Survey  +  ML AQI Forecast",
    Inches(0.4), Inches(5.72), Inches(12.5), Inches(0.56),
    size=13, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 3 — RAW DATA
# ══════════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
bg(sl)
header(sl, "🗂️  Step 1 · Raw Data", "What we started with — before any processing")
footer(sl, 3, TOTAL)

# Left — source info
border_rect(sl, Inches(0.3), Inches(1.2), Inches(5.8), Inches(5.65), ACCENT)
txt(sl, "Dataset Details", Inches(0.45), Inches(1.28),
    Inches(5.5), Inches(0.4), size=14, bold=True, color=ACCENT)

details = [
    ("Name",    "city_day.csv"),
    ("Source",  "CPCB (Govt of India) via Kaggle"),
    ("Rows",    "~29,000 daily readings"),
    ("Columns", "16 (City, Date, 12 pollutants, AQI, AQI_Bucket)"),
    ("Cities",  "26 Indian cities"),
    ("Period",  "January 2015 – July 2020"),
    ("Format",  "CSV, ~3.5 MB"),
    ("License", "Public / Government open data"),
]
for j, (k, v) in enumerate(details):
    t = Inches(1.76) + j * Inches(0.59)
    rect(sl, Inches(0.32), t, Inches(5.76), Inches(0.57),
         CARD_BG if j % 2 == 0 else RGBColor(0x14, 0x2A, 0x14))
    txt(sl, k, Inches(0.45), t + Inches(0.1), Inches(1.6), Inches(0.4),
        size=11.5, bold=True, color=LIGHT_GREEN)
    txt(sl, v, Inches(2.1), t + Inches(0.1), Inches(3.9), Inches(0.4),
        size=11.5, color=WHITE)

# Right — columns list
border_rect(sl, Inches(6.4), Inches(1.2), Inches(6.6), Inches(5.65), BORDER)
txt(sl, "16 Columns in Raw File", Inches(6.55), Inches(1.28),
    Inches(6.3), Inches(0.4), size=14, bold=True, color=ACCENT)

cols_list = [
    ("City",        "String",  "Name of monitoring city"),
    ("Date",        "String",  "YYYY-MM-DD format"),
    ("PM2.5",       "Float",   "Fine particles µg/m³"),
    ("PM10",        "Float",   "Coarse particles µg/m³"),
    ("NO / NO2 / NOx", "Float","Nitrogen compounds"),
    ("NH3",         "Float",   "Ammonia µg/m³"),
    ("CO",          "Float",   "Carbon monoxide mg/m³"),
    ("SO2",         "Float",   "Sulphur dioxide µg/m³"),
    ("O3",          "Float",   "Ozone µg/m³"),
    ("Benzene/Toluene/Xylene","Float","VOC compounds µg/m³"),
    ("AQI",         "Float",   "Computed Air Quality Index"),
    ("AQI_Bucket",  "String",  "Good / Moderate / Poor…"),
]
for j, (col, dtype, desc) in enumerate(cols_list):
    t = Inches(1.76) + j * Inches(0.42)
    rect(sl, Inches(6.42), t, Inches(6.56), Inches(0.4),
         CARD_BG if j % 2 == 0 else RGBColor(0x14, 0x2A, 0x14))
    txt(sl, col,   Inches(6.52), t + Inches(0.05), Inches(2.4), Inches(0.3), size=10.5, bold=True, color=WHITE)
    txt(sl, dtype, Inches(8.95), t + Inches(0.05), Inches(0.9), Inches(0.3), size=10,   color=YELLOW)
    txt(sl, desc,  Inches(9.9),  t + Inches(0.05), Inches(2.95), Inches(0.3), size=10,   color=GREY)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 4 — DATA UNDERSTANDING & CLEANING
# ══════════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
bg(sl)
header(sl, "🧠🧹  Steps 2 & 3 · Data Understanding and Cleaning",
       "Profiling the raw data and fixing quality issues")
footer(sl, 4, TOTAL)

# Understanding — left
border_rect(sl, Inches(0.3), Inches(1.2), Inches(6.1), Inches(5.7), ACCENT)
txt(sl, "🧠 Data Understanding", Inches(0.45), Inches(1.28),
    Inches(5.8), Inches(0.4), size=14, bold=True, color=ACCENT)

understanding = [
    ("Dataset shape",    "29,000 rows × 16 columns"),
    ("Unique cities",    "26 cities across India"),
    ("Date range",       "Jan 2015 – Jul 2020 (5.5 years)"),
    ("Missing values",   "~30% in most pollutant columns"),
    ("Xylene / Benzene", ">60% missing — rarely measured"),
    ("Null AQI rows",    "~1,000 rows — cannot be used"),
    ("Duplicate rows",   "None in original dataset"),
    ("AQI distribution", "Right-skewed, mean ~120, median ~100"),
    ("AQI range",        "Min: 7 (Shillong)  Max: 491 (Delhi)"),
]
for j, (k, v) in enumerate(understanding):
    t = Inches(1.78) + j * Inches(0.56)
    rect(sl, Inches(0.32), t, Inches(6.06), Inches(0.54),
         CARD_BG if j % 2 == 0 else RGBColor(0x14, 0x2A, 0x14))
    txt(sl, "▸ " + k, Inches(0.45), t + Inches(0.08),
        Inches(2.4), Inches(0.36), size=11, bold=True, color=LIGHT_GREEN)
    txt(sl, v, Inches(2.9), t + Inches(0.08),
        Inches(3.3), Inches(0.36), size=11, color=WHITE)

# Cleaning — right
border_rect(sl, Inches(6.6), Inches(1.2), Inches(6.4), Inches(5.7), BORDER)
txt(sl, "🧹 Data Cleaning Steps", Inches(6.75), Inches(1.28),
    Inches(6.1), Inches(0.4), size=14, bold=True, color=ACCENT)

cleaning = [
    ("Strip whitespace",    "Column names & City values trimmed"),
    ("Parse dates",         "String → datetime, invalid dates → NaT"),
    ("Drop null AQI",       "~1,000 rows with no AQI dropped"),
    ("Standardise cities",  "'DELHI', 'delhi' → 'Delhi' (title case)"),
    ("Remove negatives",    "Sensor faults → replaced with NaN"),
    ("Cap outliers",        "3×IQR fence — extreme spikes → NaN"),
    ("Impute missing",      "City-month median fills pollutant NaNs"),
    ("Validate AQI_Bucket", "Whitespace stripped, title-cased"),
]
for j, (step, desc) in enumerate(cleaning):
    t = Inches(1.78) + j * Inches(0.62)
    border_rect(sl, Inches(6.62), t, Inches(6.36), Inches(0.58), BORDER, CARD_BG)
    rect(sl, Inches(6.62), t, Inches(0.07), Inches(0.58), ACCENT)
    txt(sl, step, Inches(6.78), t + Inches(0.05),
        Inches(2.4), Inches(0.3), size=11.5, bold=True, color=WHITE)
    txt(sl, desc, Inches(6.78), t + Inches(0.3),
        Inches(6.1), Inches(0.25), size=10.5, color=GREY)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 5 — PREPROCESSING & EDA
# ══════════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
bg(sl)
header(sl, "⚙️📊  Steps 4 & 5 · Preprocessing and EDA",
       "Feature engineering and exploratory analysis")
footer(sl, 5, TOTAL)

# Preprocessing — left
border_rect(sl, Inches(0.3), Inches(1.2), Inches(6.1), Inches(5.7), ACCENT)
txt(sl, "⚙️ Preprocessing — Derived Features", Inches(0.45), Inches(1.28),
    Inches(5.8), Inches(0.4), size=14, bold=True, color=ACCENT)

features = [
    ("Year",           "Extracted from Date column"),
    ("Month",          "Numeric month (1–12) from Date"),
    ("Month_Name",     "Abbreviated name: Jan, Feb…"),
    ("Day_of_Week",    "Monday, Tuesday… from Date"),
    ("Season",         "Winter / Summer / Monsoon / Post-Monsoon"),
    ("Lockdown",       "1 if Mar 25–May 31 2020, else 0"),
    ("AQI_Bucket",     "Cleaned category label (Good, Poor…)"),
]
for j, (feat, desc) in enumerate(features):
    t = Inches(1.78) + j * Inches(0.68)
    border_rect(sl, Inches(0.32), t, Inches(6.06), Inches(0.62), BORDER, CARD_BG)
    rect(sl, Inches(0.32), t, Inches(0.07), Inches(0.62), ACCENT)
    txt(sl, feat, Inches(0.5), t + Inches(0.05),
        Inches(2.0), Inches(0.3), size=12, bold=True, color=ACCENT)
    txt(sl, desc, Inches(0.5), t + Inches(0.33),
        Inches(5.7), Inches(0.26), size=11, color=GREY)

# EDA — right
border_rect(sl, Inches(6.6), Inches(1.2), Inches(6.4), Inches(5.7), BORDER)
txt(sl, "📊 EDA — What We Explored", Inches(6.75), Inches(1.28),
    Inches(6.1), Inches(0.4), size=14, bold=True, color=ACCENT)

eda_items = [
    ("AQI distribution",    "Histogram — right-skewed, mean > median"),
    ("City rankings",       "Delhi worst, Shillong cleanest"),
    ("Seasonal patterns",   "Winter highest, Monsoon lowest AQI"),
    ("Monthly heatmaps",    "Year × Month AQI patterns per city"),
    ("Correlation matrix",  "PM2.5 ↔ AQI r = 0.92 (strongest link)"),
    ("Pollutant spread",    "Violin plots — wide spread in PM10 & NOx"),
    ("Year-wise trends",    "AQI rising in 14/26 cities (2015–2020)"),
    ("COVID lockdown",      "~32% AQI drop in Apr–May 2020"),
    ("Category breakdown",  "60%+ of days are Moderate or worse"),
]
for j, (topic, obs) in enumerate(eda_items):
    t = Inches(1.78) + j * Inches(0.56)
    rect(sl, Inches(6.62), t, Inches(6.36), Inches(0.54),
         CARD_BG if j % 2 == 0 else RGBColor(0x14, 0x2A, 0x14))
    txt(sl, "▸ " + topic, Inches(6.75), t + Inches(0.08),
        Inches(2.3), Inches(0.3), size=11, bold=True, color=LIGHT_GREEN)
    txt(sl, obs, Inches(9.1), t + Inches(0.08),
        Inches(3.75), Inches(0.3), size=10.5, color=WHITE)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 6 — VISUALISATION INSIGHTS
# ══════════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
bg(sl)
header(sl, "📈  Step 6 · Visualisation Insights",
       "11 chart types built — each with a data-driven observation")
footer(sl, 6, TOTAL)

charts = [
    ("📉 AQI Trend Line",         "Delhi AQI exceeds 200 in winter months every year — persistent chronic pollution."),
    ("🏙 City Ranking Bar",       "Top 5 worst: Delhi, Patna, Ahmedabad, Lucknow, Kolkata. Clear North–South divide."),
    ("🌸 Seasonal Bar Chart",     "Winter AQI is 40–60% higher than Monsoon across all 26 cities."),
    ("🗺 Geo-Bubble Map",         "Bubble size = mean AQI. Northern clusters visibly larger than Southern/Eastern."),
    ("📅 Month×Year Heatmap",     "Red band Nov–Jan every year. Green band Jun–Aug every year. Perfectly consistent."),
    ("🔗 Correlation Heatmap",    "PM2.5 ↔ AQI r = 0.92. O3 ↔ NOx r = −0.54 (photochemical inverse relationship)."),
    ("🍩 AQI Category Donut",     "Only ~18% of days are 'Good'. Over 50% are Moderate or worse nationally."),
    ("📦 City Box Plot",          "Delhi and Kolkata have the widest IQR — most volatile air quality cities."),
    ("🎻 Pollutant Violin",       "PM10 bimodal — one clean-air peak, one polluted-season peak. CO is narrow."),
    ("🦠 COVID Lockdown Line",    "Apr–May 2020 AQI dropped ~32% vs same period 2019. Traffic/industry impact proven."),
    ("📊 Year-wise Grouped Bar",  "2020 dip visible in every city. Upward trend from 2015–2019 in most cities."),
]

for i, (chart, insight) in enumerate(charts):
    col = i % 2
    row = i // 2
    if i == 10:
        l = Inches(3.3)
    else:
        l = Inches(0.3) + col * Inches(6.55)
    t = Inches(1.28) + row * Inches(1.14)
    border_rect(sl, l, t, Inches(6.3) if i < 10 else Inches(6.75), Inches(1.02), BORDER)
    rect(sl, l, t, Inches(0.07), Inches(1.02), ACCENT)
    txt(sl, chart, l + Inches(0.17), t + Inches(0.06),
        Inches(5.9), Inches(0.33), size=12, bold=True, color=ACCENT)
    txt(sl, "📌 " + insight, l + Inches(0.17), t + Inches(0.42),
        Inches(6.0), Inches(0.56), size=11, color=GREY)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 7 — DASHBOARD & TOOLS
# ══════════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
bg(sl)
header(sl, "🖥️  Step 7 · Dashboard & Tools Used",
       "9-page Streamlit app and the full technology stack")
footer(sl, 7, TOTAL)

# Dashboard pages — left
border_rect(sl, Inches(0.3), Inches(1.2), Inches(6.0), Inches(5.7), ACCENT)
txt(sl, "🖥 9-Page Streamlit Dashboard", Inches(0.45), Inches(1.28),
    Inches(5.7), Inches(0.4), size=14, bold=True, color=ACCENT)

pages = [
    ("🏠", "Home",              "City map, KPI cards, rankings"),
    ("📊", "City Explorer",     "AQI trend, heatmap, donut chart"),
    ("🏙", "City Comparison",   "Box plots, year-wise comparison"),
    ("🔬", "Pollutant Analysis","Correlation heatmap, trends"),
    ("🌡", "Seasonal Trends",   "Season & month patterns"),
    ("🔥", "Hotspot Finder",    "Worst air quality days"),
    ("🦠", "COVID Impact",      "Before vs lockdown comparison"),
    ("🤖", "AQI Forecast",      "Random Forest ML prediction"),
    ("📝", "Survey",            "Awareness survey + live results"),
]
for j, (icon, name, desc) in enumerate(pages):
    t = Inches(1.78) + j * Inches(0.55)
    rect(sl, Inches(0.32), t, Inches(5.96), Inches(0.52),
         CARD_BG if j % 2 == 0 else RGBColor(0x14, 0x2A, 0x14))
    txt(sl, icon, Inches(0.38), t + Inches(0.1), Inches(0.4), Inches(0.32), size=14)
    txt(sl, name, Inches(0.85), t + Inches(0.08),
        Inches(1.8), Inches(0.32), size=12, bold=True, color=WHITE)
    txt(sl, desc, Inches(2.7), t + Inches(0.08),
        Inches(3.4), Inches(0.32), size=11, color=GREY)

# Tools — right
border_rect(sl, Inches(6.6), Inches(1.2), Inches(6.4), Inches(5.7), BORDER)
txt(sl, "🛠 Tools & Technologies", Inches(6.75), Inches(1.28),
    Inches(6.1), Inches(0.4), size=14, bold=True, color=ACCENT)

tools = [
    ("🐍 Python 3.11",     "Core language for all processing and analysis"),
    ("🐼 Pandas",          "Data loading, cleaning, groupby, merging"),
    ("🔢 NumPy",           "Numerical operations and array masking"),
    ("📊 Matplotlib",      "Static charts for EDA and reporting"),
    ("🎨 Seaborn",         "Heatmaps, box plots, statistical charts"),
    ("📉 Plotly Express",  "Interactive charts with hover & zoom"),
    ("🌐 Streamlit",       "Multi-page web dashboard framework"),
    ("📓 Jupyter",         "Prototyping EDA and data exploration"),
]
for j, (tool, desc) in enumerate(tools):
    t = Inches(1.78) + j * Inches(0.62)
    border_rect(sl, Inches(6.62), t, Inches(6.36), Inches(0.56), BORDER, CARD_BG)
    rect(sl, Inches(6.62), t, Inches(0.07), Inches(0.56), LIGHT_GREEN)
    txt(sl, tool, Inches(6.78), t + Inches(0.05),
        Inches(2.2), Inches(0.3), size=12, bold=True, color=WHITE)
    txt(sl, desc, Inches(6.78), t + Inches(0.3),
        Inches(6.1), Inches(0.24), size=10.5, color=GREY)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 8 — CONCLUSION
# ══════════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
bg(sl)
rect(sl, 0, 0, W, Inches(0.5), DARK_GREEN)
rect(sl, 0, Inches(0.5), W, Inches(0.04), ACCENT)
footer(sl, 8, TOTAL)

txt(sl, "🌿 Conclusion", Inches(0.5), Inches(0.6),
    Inches(12.3), Inches(0.6), size=32, bold=True, color=ACCENT, align=PP_ALIGN.CENTER)
rect(sl, Inches(4.0), Inches(1.3), Inches(5.3), Inches(0.03), ACCENT)

summary = (
    "BreathAnalytics follows a complete data analytics pipeline — from raw CPCB government data "
    "through systematic cleaning, preprocessing, EDA, and visualisation, to a fully interactive "
    "9-page Streamlit dashboard. The project uncovers clear patterns: Delhi's chronic pollution, "
    "winter spikes, the COVID lockdown's dramatic air quality improvement, and PM2.5 as the "
    "dominant health-risk pollutant across Indian cities."
)
txt(sl, summary, Inches(0.8), Inches(1.42), Inches(11.7), Inches(1.5),
    size=14, color=GREY, align=PP_ALIGN.CENTER)

# 3 takeaway cards
for i, (icon, title, body) in enumerate([
    ("🗂️", "Real Government Data",   "29K rows from CPCB\nmonitoring stations\n2015–2020"),
    ("🧹", "Full Data Pipeline",      "Raw → Clean → EDA\n→ Visualise → Dashboard\nAll 6 steps implemented"),
    ("🌿", "Actionable Insights",     "Delhi 22× WHO limit\nWinter is worst season\nLockdown proved impact"),
]):
    l = Inches(0.8) + i * Inches(4.0)
    border_rect(sl, l, Inches(3.1), Inches(3.7), Inches(2.6), ACCENT)
    txt(sl, icon, l, Inches(3.2), Inches(3.7), Inches(0.7),
        size=36, align=PP_ALIGN.CENTER)
    txt(sl, title, l, Inches(3.92), Inches(3.7), Inches(0.42),
        size=14, bold=True, color=ACCENT, align=PP_ALIGN.CENTER)
    txt(sl, body, l, Inches(4.38), Inches(3.7), Inches(1.1),
        size=12, color=GREY, align=PP_ALIGN.CENTER)

rect(sl, Inches(3.5), Inches(5.72), Inches(6.3), Inches(0.03), ACCENT)
txt(sl, "Team: Ananya M K  ·  Meena T A  ·  Akshatha R     |     Guide: Dr Chaitra R",
    Inches(0.5), Inches(5.82), Inches(12.3), Inches(0.4),
    size=13, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
txt(sl, "BMSCE  ·  Dept. of CSE  ·  Data Exploration & Visualisation  ·  2024–25",
    Inches(0.5), Inches(6.22), Inches(12.3), Inches(0.4),
    size=12, color=GREY, align=PP_ALIGN.CENTER)

# ── Save ──────────────────────────────────────────────────────────────────────
out = r"c:\Users\Akshatha R\OneDrive\文档\DEV_Project\breathalytics\BreathAnalytics_Workflow.pptx"
prs.save(out)
print(f"✅  Saved: {out}")
print(f"   Slides: {len(prs.slides)}")

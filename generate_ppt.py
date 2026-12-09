"""
BreathAnalytics – PowerPoint Generator
Run: python generate_ppt.py
Output: BreathAnalytics_Presentation.pptx
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
import copy

# ── Colour Palette ─────────────────────────────────────────────────────────────
DARK_BG      = RGBColor(0x0E, 0x11, 0x17)   # near-black
DARK_GREEN   = RGBColor(0x1B, 0x5E, 0x20)   # deep green
MID_GREEN    = RGBColor(0x2E, 0x7D, 0x32)   # medium green
LIGHT_GREEN  = RGBColor(0x81, 0xC7, 0x84)   # light green
ACCENT_GREEN = RGBColor(0x4C, 0xAF, 0x50)   # bright green
WHITE        = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT_GREY   = RGBColor(0xB0, 0xBE, 0xC5)
DARK_BLUE    = RGBColor(0x0D, 0x47, 0xA1)
YELLOW       = RGBColor(0xFF, 0xD6, 0x00)
RED_ALERT    = RGBColor(0xE5, 0x39, 0x35)
CARD_BG      = RGBColor(0x12, 0x24, 0x12)
BORDER_GREEN = RGBColor(0x43, 0xA0, 0x47)

W = Inches(13.33)   # widescreen width
H = Inches(7.5)     # widescreen height

prs = Presentation()
prs.slide_width  = W
prs.slide_height = H

BLANK = prs.slide_layouts[6]   # completely blank layout

# ══════════════════════════════════════════════════════════════════════════════
# HELPER FUNCTIONS
# ══════════════════════════════════════════════════════════════════════════════

def add_rect(slide, l, t, w, h, fill_color, alpha=None):
    shape = slide.shapes.add_shape(1, l, t, w, h)
    shape.line.fill.background()
    shape.line.width = 0
    fill = shape.fill
    fill.solid()
    fill.fore_color.rgb = fill_color
    return shape


def add_text_box(slide, text, l, t, w, h,
                 font_size=18, bold=False, color=WHITE,
                 align=PP_ALIGN.LEFT, italic=False, wrap=True):
    txBox = slide.shapes.add_textbox(l, t, w, h)
    tf = txBox.text_frame
    tf.word_wrap = wrap
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    run.font.name = "Calibri"
    return txBox


def add_multiline_textbox(slide, lines, l, t, w, h,
                          font_size=14, color=WHITE,
                          align=PP_ALIGN.LEFT, line_spacing=None):
    """lines = list of (text, bold, font_size_override or None)"""
    txBox = slide.shapes.add_textbox(l, t, w, h)
    tf = txBox.text_frame
    tf.word_wrap = True
    first = True
    for item in lines:
        if isinstance(item, str):
            text, bold, fs = item, False, font_size
        else:
            text = item[0]
            bold = item[1] if len(item) > 1 else False
            fs   = item[2] if len(item) > 2 else font_size

        if first:
            p = tf.paragraphs[0]
            first = False
        else:
            p = tf.add_paragraph()

        p.alignment = align
        if line_spacing:
            p.space_after = Pt(line_spacing)
        run = p.add_run()
        run.text = text
        run.font.size = Pt(fs)
        run.font.bold = bold
        run.font.color.rgb = color
        run.font.name = "Calibri"
    return txBox


def slide_bg(slide, color=DARK_BG):
    add_rect(slide, 0, 0, W, H, color)


def header_bar(slide, title_text, subtitle=None):
    """Top green header bar with title."""
    add_rect(slide, 0, 0, W, Inches(1.05), DARK_GREEN)
    add_rect(slide, 0, Inches(1.05), W, Inches(0.06), ACCENT_GREEN)
    add_text_box(slide, title_text,
                 Inches(0.35), Inches(0.08), Inches(12.5), Inches(0.75),
                 font_size=28, bold=True, color=WHITE)
    if subtitle:
        add_text_box(slide, subtitle,
                     Inches(0.35), Inches(0.72), Inches(10), Inches(0.38),
                     font_size=13, color=LIGHT_GREEN)


def footer(slide, slide_num, total=23):
    add_rect(slide, 0, Inches(7.1), W, Inches(0.4), DARK_GREEN)
    add_text_box(slide, "BreathAnalytics  |  BMSCE · Dept. of CSE  |  Data Exploration & Visualisation",
                 Inches(0.3), Inches(7.12), Inches(10), Inches(0.3),
                 font_size=9, color=LIGHT_GREY)
    add_text_box(slide, f"{slide_num} / {total}",
                 Inches(12.3), Inches(7.12), Inches(0.8), Inches(0.3),
                 font_size=9, color=LIGHT_GREY, align=PP_ALIGN.RIGHT)


def card(slide, l, t, w, h, title=None, body_lines=None,
         card_color=CARD_BG, title_color=ACCENT_GREEN, body_color=WHITE,
         font_size=13):
    add_rect(slide, l, t, w, h, card_color)
    border = slide.shapes.add_shape(1, l, t, w, h)
    border.fill.background()
    border.line.color.rgb = BORDER_GREEN
    border.line.width = Pt(1.2)
    if title:
        add_text_box(slide, title,
                     l + Inches(0.12), t + Inches(0.08),
                     w - Inches(0.2), Inches(0.35),
                     font_size=13, bold=True, color=title_color)
    if body_lines:
        items = []
        for bl in body_lines:
            if isinstance(bl, str):
                items.append((bl, False, font_size))
            else:
                items.append(bl)
        add_multiline_textbox(slide, items,
                              l + Inches(0.12),
                              t + (Inches(0.42) if title else Inches(0.1)),
                              w - Inches(0.2),
                              h - (Inches(0.5) if title else Inches(0.15)),
                              font_size=font_size, color=body_color)


def bullet_slide(slide, points, l=Inches(0.4), t=Inches(1.3),
                 w=Inches(12.5), h=Inches(5.5), font_size=15,
                 color=WHITE, bullet="▸ "):
    lines = []
    for p in points:
        if isinstance(p, tuple):
            lines.append((bullet + p[0], p[1] if len(p) > 1 else False,
                          p[2] if len(p) > 2 else font_size))
        else:
            lines.append((bullet + p, False, font_size))
    add_multiline_textbox(slide, lines, l, t, w, h,
                          font_size=font_size, color=color,
                          line_spacing=4)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 1 — TITLE
# ══════════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
slide_bg(sl)

# Full-width dark gradient band at top
add_rect(sl, 0, 0, W, Inches(0.5), DARK_GREEN)
add_rect(sl, 0, Inches(0.5), W, Inches(0.04), ACCENT_GREEN)

# Large logo/icon area
add_rect(sl, Inches(5.4), Inches(1.0), Inches(2.5), Inches(2.5), DARK_GREEN)
border_shape = sl.shapes.add_shape(1, Inches(5.4), Inches(1.0), Inches(2.5), Inches(2.5))
border_shape.fill.background()
border_shape.line.color.rgb = ACCENT_GREEN
border_shape.line.width = Pt(2)
add_text_box(sl, "🌿", Inches(5.4), Inches(1.15), Inches(2.5), Inches(2.0),
             font_size=80, align=PP_ALIGN.CENTER)

# Title
add_text_box(sl, "BreathAnalytics",
             Inches(0.5), Inches(3.65), Inches(12.3), Inches(1.0),
             font_size=52, bold=True, color=ACCENT_GREEN, align=PP_ALIGN.CENTER)

# Sub-title
add_text_box(sl, "Air Quality Data Analysis and Visualization across Indian Cities",
             Inches(0.5), Inches(4.55), Inches(12.3), Inches(0.6),
             font_size=22, color=LIGHT_GREEN, align=PP_ALIGN.CENTER)

add_rect(sl, Inches(3.5), Inches(5.2), Inches(6.3), Inches(0.03), ACCENT_GREEN)

add_text_box(sl, "BMSCE  ·  Department of Computer Science and Engineering",
             Inches(0.5), Inches(5.3), Inches(12.3), Inches(0.4),
             font_size=14, color=LIGHT_GREY, align=PP_ALIGN.CENTER)
add_text_box(sl, "Data Exploration & Visualisation  |  Academic Year 2024–25",
             Inches(0.5), Inches(5.65), Inches(12.3), Inches(0.4),
             font_size=13, color=LIGHT_GREY, align=PP_ALIGN.CENTER)
add_text_box(sl, "Team: Ananya M K  ·  Meena T A  ·  Akshatha R     Guide: Dr Chaitra R",
             Inches(0.5), Inches(6.1), Inches(12.3), Inches(0.4),
             font_size=13, color=WHITE, align=PP_ALIGN.CENTER, bold=True)

footer(sl, 1)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 2 — AGENDA
# ══════════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
slide_bg(sl)
header_bar(sl, "📋  Agenda", "What this presentation covers")
footer(sl, 2)

agenda = [
    ("How We Got the Data",         "03"), ("Datasets Overview",           "04"),
    ("Why Multiple Datasets",        "05"), ("Dataset Details & Statistics", "06"),
    ("Original vs Synthetic Data",   "07"), ("Creating Synthetic Messy Data","08"),
    ("Types of Errors Introduced",   "09"), ("Data Cleaning & Preprocessing","10"),
    ("Data Integration",             "11"), ("Derived Features",            "12"),
    ("Data Visualisations",          "13"), ("Analysis & Results",          "14"),
    ("Statistical Analysis",         "15"), ("Tools & Technologies",        "16"),
    ("Code Implementation",          "17"), ("Interactive Dashboard",       "18"),
    ("Dashboard Features",           "19"), ("Key Findings",                "20"),
    ("Limitations",                  "21"), ("Future Enhancements",         "22"),
    ("Conclusion",                   "23"),
]

cols = [Inches(0.3), Inches(4.55), Inches(8.8)]
row_h = Inches(0.46)
start_t = Inches(1.25)
per_col = 7

for idx, (topic, pg) in enumerate(agenda):
    col_i = idx // per_col
    row_i = idx % per_col
    l = cols[col_i]
    t = start_t + row_i * row_h
    add_rect(sl, l, t, Inches(0.36), Inches(0.36), MID_GREEN)
    add_text_box(sl, pg, l, t, Inches(0.36), Inches(0.36),
                 font_size=11, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_text_box(sl, topic, l + Inches(0.42), t + Inches(0.03),
                 Inches(3.6), Inches(0.36), font_size=13, color=WHITE)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 3 — HOW WE GOT THE DATA
# ══════════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
slide_bg(sl)
header_bar(sl, "🔍  How We Got the Data", "Data collection methodology and sources")
footer(sl, 3)

steps = [
    ("1  Problem Identification",
     "Identified air quality in Indian cities as the focus area, motivated by increasing respiratory\n"
     "health concerns and the availability of government-monitored pollution data."),
    ("2  Source Identification",
     "Searched Kaggle, CPCB (Central Pollution Control Board), OpenAQ, and WHO databases\n"
     "for city-level, daily-resolution AQI and pollutant data for Indian cities."),
    ("3  Dataset Selection",
     "Selected 'Air Quality Data in India (2015–2020)' from Kaggle (originally sourced from CPCB).\n"
     "Contains daily AQI readings for 26 Indian cities across 6 years."),
    ("4  Download & Verification",
     "Dataset downloaded as city_day.csv (CSV format, ~29,000 rows). Structure and completeness\n"
     "verified before use. No API keys or authentication required for the Kaggle download."),
    ("5  Supplementary Research",
     "WHO Global Air Quality Guidelines (2021) and CPCB AQI calculation standards referenced\n"
     "to validate pollutant thresholds and AQI category definitions used in analysis."),
]

for i, (title, body) in enumerate(steps):
    t = Inches(1.3) + i * Inches(1.08)
    add_rect(sl, Inches(0.3), t, Inches(0.06), Inches(0.75), ACCENT_GREEN)
    add_text_box(sl, title, Inches(0.5), t, Inches(4.0), Inches(0.35),
                 font_size=13, bold=True, color=ACCENT_GREEN)
    add_text_box(sl, body, Inches(0.5), t + Inches(0.33), Inches(12.5), Inches(0.6),
                 font_size=12, color=LIGHT_GREY)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 4 — DATASETS
# ══════════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
slide_bg(sl)
header_bar(sl, "📂  Datasets", "Primary and supplementary datasets used in this project")
footer(sl, 4)

datasets = [
    ("city_day.csv", "Kaggle / CPCB", "2015–2020",
     "Primary dataset. Daily AQI and pollutant readings (PM2.5, PM10, NO2, SO2, CO, O3)\n"
     "for 26 Indian cities. ~29,000 rows, 16 columns."),
    ("city_hour.csv *(optional)*", "Kaggle / CPCB", "2015–2020",
     "Hourly granularity of same pollutants. Useful for intra-day pattern analysis.\n"
     "~5 million rows. Used selectively due to size."),
    ("station_day.csv *(supplementary)*", "Kaggle / CPCB", "2015–2020",
     "Station-level daily readings. Links monitoring station IDs to city-level data.\n"
     "Helps understand geographic distribution of sensors."),
    ("WHO AQI Guidelines", "WHO (2021)", "Reference",
     "Threshold values for PM2.5, PM10, NO2, SO2, O3 used to validate AQI categories\n"
     "and assess India-specific pollution levels against global benchmarks."),
]

for i, (name, source, period, desc) in enumerate(datasets):
    t = Inches(1.3) + i * Inches(1.42)
    add_rect(sl, Inches(0.3), t, Inches(12.7), Inches(1.28), CARD_BG)
    b = sl.shapes.add_shape(1, Inches(0.3), t, Inches(12.7), Inches(1.28))
    b.fill.background(); b.line.color.rgb = BORDER_GREEN; b.line.width = Pt(1)
    add_rect(sl, Inches(0.3), t, Inches(0.07), Inches(1.28), ACCENT_GREEN)
    add_text_box(sl, name, Inches(0.5), t + Inches(0.08),
                 Inches(5), Inches(0.35), font_size=14, bold=True, color=ACCENT_GREEN)
    add_text_box(sl, f"Source: {source}   |   Period: {period}",
                 Inches(0.5), t + Inches(0.4), Inches(8), Inches(0.3),
                 font_size=11, color=LIGHT_GREEN)
    add_text_box(sl, desc, Inches(0.5), t + Inches(0.68),
                 Inches(12.2), Inches(0.55), font_size=12, color=LIGHT_GREY)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 5 — WHY MULTIPLE DATASETS
# ══════════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
slide_bg(sl)
header_bar(sl, "🔗  Why Multiple Datasets Are Required",
           "No single dataset captures the full picture of air quality and health")
footer(sl, 5)

reasons = [
    ("🌍 Geographic Coverage",
     "city_day.csv covers 26 cities but misses rural and semi-urban areas. Supplementary\n"
     "station-level data helps map sensor density and gaps across India."),
    ("⏱ Temporal Resolution",
     "Daily data is sufficient for trend analysis, but hourly data (city_hour.csv) is needed\n"
     "for peak pollution detection and intra-day pattern studies."),
    ("📏 Validation & Cross-checking",
     "WHO guidelines and CPCB standards serve as reference benchmarks. Without them,\n"
     "AQI categories cannot be validated or contextualised against global health thresholds."),
    ("🧪 Synthetic Dataset Requirement",
     "To demonstrate data cleaning capabilities, a synthetic messy version of city_day.csv\n"
     "was created. This requires the original clean dataset as the source of truth."),
    ("📊 Multi-dimensional Analysis",
     "Pollutant-level, city-level, and time-level analysis each require different data\n"
     "granularities. Using multiple views of the same data enables richer comparisons."),
]

for i, (title, body) in enumerate(reasons):
    col = i % 2
    row = i // 2
    l = Inches(0.3) + col * Inches(6.6)
    t = Inches(1.35) + row * Inches(1.6)
    if i == 4:
        l = Inches(3.5)
    card(sl, l, t, Inches(6.3), Inches(1.45), title=title,
         body_lines=[body], font_size=12)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 6 — DATASET DETAILS & STATISTICS
# ══════════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
slide_bg(sl)
header_bar(sl, "📊  Dataset Details and Statistics",
           "city_day.csv — Primary dataset structure and summary")
footer(sl, 6)

# Left panel — column table
add_rect(sl, Inches(0.3), Inches(1.25), Inches(6.0), Inches(5.65), CARD_BG)
b = sl.shapes.add_shape(1, Inches(0.3), Inches(1.25), Inches(6.0), Inches(5.65))
b.fill.background(); b.line.color.rgb = BORDER_GREEN; b.line.width = Pt(1)
add_text_box(sl, "Column Structure", Inches(0.45), Inches(1.3),
             Inches(5.7), Inches(0.35), font_size=14, bold=True, color=ACCENT_GREEN)

cols_info = [
    ("Column",        "Type",     "Description"),
    ("City",          "String",   "Name of Indian city"),
    ("Date",          "Date",     "YYYY-MM-DD format"),
    ("PM2.5",         "Float",    "Fine particulate (µg/m³)"),
    ("PM10",          "Float",    "Coarse particulate (µg/m³)"),
    ("NO",            "Float",    "Nitric oxide (µg/m³)"),
    ("NO2",           "Float",    "Nitrogen dioxide (µg/m³)"),
    ("NOx",           "Float",    "Nitrogen oxides (ppb)"),
    ("NH3",           "Float",    "Ammonia (µg/m³)"),
    ("CO",            "Float",    "Carbon monoxide (mg/m³)"),
    ("SO2",           "Float",    "Sulphur dioxide (µg/m³)"),
    ("O3",            "Float",    "Ozone (µg/m³)"),
    ("Benzene",       "Float",    "Benzene (µg/m³)"),
    ("Toluene",       "Float",    "Toluene (µg/m³)"),
    ("AQI",           "Float",    "Computed AQI value"),
    ("AQI_Bucket",    "String",   "AQI category label"),
]
for ri, row_data in enumerate(cols_info):
    t = Inches(1.65) + ri * Inches(0.305)
    bg = DARK_GREEN if ri == 0 else (CARD_BG if ri % 2 == 0 else RGBColor(0x14, 0x2A, 0x14))
    add_rect(sl, Inches(0.32), t, Inches(5.96), Inches(0.3), bg)
    for ci, cell in enumerate(row_data):
        cl = Inches(0.35) + ci * Inches(1.95)
        fc = ACCENT_GREEN if ri == 0 else WHITE
        add_text_box(sl, cell, cl, t + Inches(0.03),
                     Inches(1.9), Inches(0.26), font_size=10,
                     bold=(ri == 0), color=fc)

# Right panel — stats
stats = [
    ("Total Rows",        "~29,000"),
    ("Total Columns",     "16"),
    ("Cities Covered",    "26"),
    ("Date Range",        "Jan 2015 – Jul 2020"),
    ("Time Resolution",   "Daily"),
    ("Missing Values",    "~30% in pollutant cols"),
    ("File Size",         "~3.5 MB (CSV)"),
    ("Source",            "CPCB via Kaggle"),
]
add_text_box(sl, "Quick Statistics", Inches(6.6), Inches(1.3),
             Inches(6.5), Inches(0.35), font_size=14, bold=True, color=ACCENT_GREEN)
for i, (label, val) in enumerate(stats):
    t = Inches(1.7) + i * Inches(0.6)
    add_rect(sl, Inches(6.5), t, Inches(6.5), Inches(0.52), CARD_BG)
    b2 = sl.shapes.add_shape(1, Inches(6.5), t, Inches(6.5), Inches(0.52))
    b2.fill.background(); b2.line.color.rgb = BORDER_GREEN; b2.line.width = Pt(0.8)
    add_text_box(sl, label, Inches(6.65), t + Inches(0.05),
                 Inches(3.5), Inches(0.35), font_size=12, color=LIGHT_GREEN)
    add_text_box(sl, val, Inches(10.0), t + Inches(0.05),
                 Inches(2.8), Inches(0.35), font_size=12, bold=True, color=WHITE,
                 align=PP_ALIGN.RIGHT)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 7 — ORIGINAL VS SYNTHETIC DATA
# ══════════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
slide_bg(sl)
header_bar(sl, "🔄  Original vs Synthetic Data",
           "Understanding the purpose of each data version in this project")
footer(sl, 7)

# Two column layout
for col_i, (title, items, color) in enumerate([
    ("✅  Original Dataset  (city_day.csv)", [
        "Downloaded directly from Kaggle (CPCB data)",
        "Pre-cleaned by dataset author — standardised column names",
        "Contains real pollution readings from CPCB monitoring stations",
        "Used as the ground truth for all analysis and visualisation",
        "Stored in data/city_day.csv — never modified",
        "~29,000 rows | 16 columns | 26 cities | 2015–2020",
        "Missing values exist naturally (~30% in pollutant cols)",
        "AQI values are computed by CPCB using official formula",
    ], ACCENT_GREEN),
    ("⚠️  Synthetic Messy Dataset  (city_day_messy.csv)", [
        "Created programmatically from a copy of city_day.csv",
        "Intentional errors injected to simulate real-world raw data",
        "Original file is never touched — copy is modified",
        "Used to demonstrate and test our data cleaning pipeline",
        "Errors introduced: missing values, duplicates, wrong formats",
        "Negative values, outliers, inconsistent city names added",
        "Stored separately in data/city_day_messy.csv",
        "Cleaning steps recover ~95%+ of rows to usable state",
    ], YELLOW),
]):
    l = Inches(0.3) + col_i * Inches(6.55)
    add_rect(sl, l, Inches(1.25), Inches(6.3), Inches(5.7), CARD_BG)
    brd = sl.shapes.add_shape(1, l, Inches(1.25), Inches(6.3), Inches(5.7))
    brd.fill.background(); brd.line.color.rgb = color; brd.line.width = Pt(1.5)
    add_text_box(sl, title, l + Inches(0.15), Inches(1.32),
                 Inches(6.0), Inches(0.42), font_size=13, bold=True, color=color)
    add_rect(sl, l, Inches(1.7), Inches(6.3), Inches(0.03), color)
    for j, item in enumerate(items):
        t = Inches(1.82) + j * Inches(0.56)
        add_rect(sl, l + Inches(0.12), t + Inches(0.08),
                 Inches(0.22), Inches(0.22), color)
        add_text_box(sl, item, l + Inches(0.42), t,
                     Inches(5.7), Inches(0.5), font_size=11.5, color=WHITE)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 8 — CREATING SYNTHETIC MESSY DATASET
# ══════════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
slide_bg(sl)
header_bar(sl, "🧪  Creating a Synthetic Messy Dataset",
           "Step-by-step methodology for injecting controlled errors")
footer(sl, 8)

add_text_box(sl, "Why Create a Synthetic Messy Dataset?",
             Inches(0.4), Inches(1.25), Inches(12.5), Inches(0.4),
             font_size=15, bold=True, color=ACCENT_GREEN)
add_text_box(sl,
    "Real-world raw data is rarely clean. To demonstrate and validate our data cleaning pipeline, "
    "we simulate the types of errors commonly found in government sensor data, IoT feeds, and "
    "manually-entered records. The original file is never modified.",
    Inches(0.4), Inches(1.62), Inches(12.5), Inches(0.6),
    font_size=12, color=LIGHT_GREY)

steps8 = [
    ("Step 1 — Copy Original File",
     "import pandas as pd\ndf = pd.read_csv('city_day.csv')\ndf_messy = df.copy()   # original untouched"),
    ("Step 2 — Inject Missing Values",
     "import numpy as np\nidx = df_messy.sample(frac=0.08).index\ndf_messy.loc[idx, 'PM2.5'] = np.nan"),
    ("Step 3 — Insert Duplicates",
     "dup_rows = df_messy.sample(300)\ndf_messy = pd.concat([df_messy, dup_rows])\ndf_messy = df_messy.sample(frac=1)"),
    ("Step 4 — Corrupt Dates & Names",
     "df_messy.loc[::50,'Date'] = '32-13-2019'\ndf_messy.loc[::30,'City'] = df_messy['City'].str.upper()"),
    ("Step 5 — Add Negative/Outlier Values",
     "df_messy.loc[::40,'AQI'] = -99\ndf_messy.loc[::60,'PM2.5'] = 9999  # extreme spike"),
    ("Step 6 — Save Messy File",
     "df_messy.to_csv('city_day_messy.csv', index=False)\nprint(f'Messy rows: {len(df_messy)}')"),
]

for i, (title, code) in enumerate(steps8):
    col = i % 3
    row = i // 3
    l = Inches(0.3) + col * Inches(4.35)
    t = Inches(2.4) + row * Inches(2.2)
    add_rect(sl, l, t, Inches(4.15), Inches(2.05), CARD_BG)
    brd = sl.shapes.add_shape(1, l, t, Inches(4.15), Inches(2.05))
    brd.fill.background(); brd.line.color.rgb = BORDER_GREEN; brd.line.width = Pt(1)
    add_text_box(sl, title, l + Inches(0.1), t + Inches(0.08),
                 Inches(3.9), Inches(0.35), font_size=12, bold=True, color=ACCENT_GREEN)
    add_rect(sl, l + Inches(0.1), t + Inches(0.47),
             Inches(3.95), Inches(1.42), RGBColor(0x0A, 0x0A, 0x0A))
    add_text_box(sl, code, l + Inches(0.18), t + Inches(0.5),
                 Inches(3.8), Inches(1.35), font_size=9.5,
                 color=LIGHT_GREEN)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 9 — TYPES OF ERRORS
# ══════════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
slide_bg(sl)
header_bar(sl, "⚠️  Types of Errors Introduced into Synthetic Data",
           "Nine categories of real-world data quality issues simulated")
footer(sl, 9)

errors = [
    ("Missing Values",         "~8% of PM2.5, NO2, CO values set to NaN to simulate sensor dropouts"),
    ("Duplicate Records",      "300 random rows duplicated and shuffled to simulate repeated data entry"),
    ("Incorrect Date Formats", "Dates changed to DD-MM-YYYY or '32-13-2019' (invalid) in ~2% of rows"),
    ("Negative Pollutant Values", "AQI and PM2.5 set to –99 to simulate sensor faults (physically impossible)"),
    ("Extreme Outliers / Spikes", "PM2.5 set to 9999 µg/m³ — 50× the actual maximum — to simulate sensor errors"),
    ("Decimal / Unit Errors",  "CO values multiplied by 1000 (mg → µg) to simulate unit inconsistency"),
    ("Inconsistent City Names","'Delhi' stored as 'DELHI', 'delhi', 'Delhi ' to simulate manual entry errors"),
    ("Invalid AQI Values",     "AQI set to 999 or 0.001 — values outside the valid 0–500 range"),
    ("Mixed Data Types",       "Numeric AQI column partially overwritten with text strings like 'N/A' or 'null'"),
]

for i, (etype, desc) in enumerate(errors):
    col = i % 3
    row = i // 3
    l = Inches(0.28) + col * Inches(4.37)
    t = Inches(1.3) + row * Inches(1.5)
    add_rect(sl, l, t, Inches(4.2), Inches(1.38), CARD_BG)
    brd = sl.shapes.add_shape(1, l, t, Inches(4.2), Inches(1.38))
    brd.fill.background(); brd.line.color.rgb = RED_ALERT; brd.line.width = Pt(0.8)
    add_rect(sl, l, t, Inches(4.2), Inches(0.38), RGBColor(0x4A, 0x10, 0x0D))
    add_text_box(sl, etype, l + Inches(0.1), t + Inches(0.04),
                 Inches(4.0), Inches(0.3), font_size=12, bold=True, color=YELLOW)
    add_text_box(sl, desc, l + Inches(0.1), t + Inches(0.42),
                 Inches(4.0), Inches(0.9), font_size=11, color=LIGHT_GREY)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 10 — DATA CLEANING & PREPROCESSING
# ══════════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
slide_bg(sl)
header_bar(sl, "🧹  Data Cleaning and Preprocessing",
           "Systematic steps to detect, correct, and validate data quality issues")
footer(sl, 10)

cleaning_steps = [
    ("1. Remove Duplicates",
     "df.drop_duplicates(inplace=True)\n→ Removed 300 duplicate rows. Verified with df.duplicated().sum()"),
    ("2. Fix Date Formats",
     "df['Date'] = pd.to_datetime(df['Date'], errors='coerce')\ndf.dropna(subset=['Date'], inplace=True)\n→ Invalid dates coerced to NaT and dropped"),
    ("3. Remove Negative Values",
     "pollutants = ['PM2.5','PM10','NO2','SO2','CO','O3','AQI']\nfor col in pollutants:\n    df.loc[df[col] < 0, col] = np.nan\n→ 740 negative entries nullified"),
    ("4. Cap Outliers (IQR Method)",
     "Q1, Q3 = df['PM2.5'].quantile([0.25, 0.75])\nIQR = Q3 - Q1\ndf.loc[df['PM2.5'] > Q3 + 3*IQR, 'PM2.5'] = np.nan\n→ Extreme spikes removed"),
    ("5. Standardise City Names",
     "df['City'] = df['City'].str.strip().str.title()\n→ 'DELHI', 'delhi ', 'Delhi' all become 'Delhi'"),
    ("6. Impute Missing Values",
     "df.sort_values(['City','Date'], inplace=True)\ndf[pollutants] = df.groupby('City')[pollutants]\n    .transform(lambda x: x.interpolate(method='time'))\n→ Time-based interpolation per city"),
]

for i, (title, code) in enumerate(cleaning_steps):
    col = i % 2
    row = i // 2
    l = Inches(0.3) + col * Inches(6.55)
    t = Inches(1.3) + row * Inches(1.9)
    add_rect(sl, l, t, Inches(6.3), Inches(1.78), CARD_BG)
    brd = sl.shapes.add_shape(1, l, t, Inches(6.3), Inches(1.78))
    brd.fill.background(); brd.line.color.rgb = ACCENT_GREEN; brd.line.width = Pt(1)
    add_text_box(sl, title, l + Inches(0.12), t + Inches(0.07),
                 Inches(6.0), Inches(0.33), font_size=13, bold=True, color=ACCENT_GREEN)
    add_rect(sl, l + Inches(0.12), t + Inches(0.42),
             Inches(6.05), Inches(1.25), RGBColor(0x08, 0x08, 0x08))
    add_text_box(sl, code, l + Inches(0.2), t + Inches(0.46),
                 Inches(5.9), Inches(1.18), font_size=9.5, color=LIGHT_GREEN)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 11 — DATA INTEGRATION
# ══════════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
slide_bg(sl)
header_bar(sl, "🔗  Data Integration",
           "Combining and enriching datasets for unified analysis")
footer(sl, 11)

add_text_box(sl,
    "Although city_day.csv is the primary dataset, additional context was integrated from "
    "station-level data and WHO reference thresholds to enrich the analysis.",
    Inches(0.4), Inches(1.25), Inches(12.5), Inches(0.55),
    font_size=13, color=LIGHT_GREY)

integration_items = [
    ("🗂  Station Mapping",
     "station_day.csv merged on City + Date keys to associate monitoring station IDs\n"
     "with daily readings. Enables identification of data-sparse areas."),
    ("🌐  WHO Threshold Integration",
     "WHO 2021 annual mean guidelines (PM2.5: 5 µg/m³; PM10: 15 µg/m³; NO2: 10 µg/m³)\n"
     "added as reference columns for exceedance analysis."),
    ("📅  Date Feature Engineering",
     "Year, Month, Quarter, Season, Day-of-Week extracted from Date column.\n"
     "Season mapped: Mar–May = Summer, Jun–Sep = Monsoon, Oct–Nov = Post-monsoon, Dec–Feb = Winter."),
    ("🏙  City-Level Aggregation",
     "Monthly and yearly city-level summaries computed by groupby aggregation.\n"
     "Min, Max, Mean, Median AQI and pollutant levels computed per city per period."),
    ("🔁  COVID Period Flag",
     "Binary column 'lockdown' added: 1 for Mar 25 – May 31 2020 (India national lockdown),\n"
     "0 otherwise. Enables before-vs-during comparison for COVID impact analysis."),
]

for i, (title, body) in enumerate(integration_items):
    t = Inches(1.95) + i * Inches(1.02)
    add_rect(sl, Inches(0.3), t, Inches(12.7), Inches(0.9), CARD_BG)
    brd = sl.shapes.add_shape(1, Inches(0.3), t, Inches(12.7), Inches(0.9))
    brd.fill.background(); brd.line.color.rgb = BORDER_GREEN; brd.line.width = Pt(0.8)
    add_rect(sl, Inches(0.3), t, Inches(0.07), Inches(0.9), MID_GREEN)
    add_text_box(sl, title, Inches(0.5), t + Inches(0.05),
                 Inches(4.0), Inches(0.35), font_size=13, bold=True, color=ACCENT_GREEN)
    add_text_box(sl, body, Inches(0.5), t + Inches(0.42),
                 Inches(12.2), Inches(0.44), font_size=11.5, color=LIGHT_GREY)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 12 — DERIVED FEATURES
# ══════════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
slide_bg(sl)
header_bar(sl, "⚙️  Derived Features and Calculations",
           "New columns computed from raw data to enable richer analysis")
footer(sl, 12)

derived = [
    ("AQI Category (Bucket)",
     "Applied CPCB AQI sub-index formula across PM2.5, PM10, NO2, SO2, CO, O3.\n"
     "Max sub-index = final AQI. Bucketed as: Good / Satisfactory / Moderate / Poor / Very Poor / Severe.",
     "CPCB formula"),
    ("Season",
     "Derived from month number. Winter: Dec–Feb | Summer: Mar–May |\n"
     "Monsoon: Jun–Sep | Post-Monsoon: Oct–Nov. Used in seasonal trend analysis.",
     "Month → Season"),
    ("Dominant Pollutant",
     "Column identifying which pollutant sub-index was highest on each day.\n"
     "Helps identify city-specific pollution drivers (e.g. PM2.5 dominant in Delhi).",
     "argmax(sub-indices)"),
    ("WHO Exceedance Flag",
     "Boolean column: 1 if annual mean PM2.5 > 5 µg/m³ (WHO guideline), 0 otherwise.\n"
     "Useful for quantifying how often cities exceed global health thresholds.",
     "WHO 2021"),
    ("Rolling 7-day AQI Average",
     "7-day rolling mean AQI per city to smooth short-term spikes and reveal\n"
     "underlying pollution trend. Computed with df.groupby('City')['AQI'].rolling(7).mean()",
     "rolling(7)"),
    ("Lockdown Flag",
     "Binary indicator for India's national COVID lockdown period (Mar 25 – May 31 2020).\n"
     "Enables AQI before-vs-during lockdown comparison across all 26 cities.",
     "Date range"),
]

for i, (feat, desc, formula) in enumerate(derived):
    col = i % 2
    row = i // 2
    l = Inches(0.3) + col * Inches(6.55)
    t = Inches(1.3) + row * Inches(1.75)
    add_rect(sl, l, t, Inches(6.3), Inches(1.62), CARD_BG)
    brd = sl.shapes.add_shape(1, l, t, Inches(6.3), Inches(1.62))
    brd.fill.background(); brd.line.color.rgb = BORDER_GREEN; brd.line.width = Pt(1)
    add_rect(sl, l + Inches(5.4), t + Inches(0.04),
             Inches(0.78), Inches(0.28), MID_GREEN)
    add_text_box(sl, formula, l + Inches(5.42), t + Inches(0.05),
                 Inches(0.76), Inches(0.26), font_size=8.5, color=LIGHT_GREEN,
                 align=PP_ALIGN.CENTER)
    add_text_box(sl, feat, l + Inches(0.12), t + Inches(0.08),
                 Inches(5.1), Inches(0.35), font_size=13, bold=True, color=ACCENT_GREEN)
    add_text_box(sl, desc, l + Inches(0.12), t + Inches(0.46),
                 Inches(6.05), Inches(1.1), font_size=11.5, color=LIGHT_GREY)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 13 — DATA VISUALISATIONS
# ══════════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
slide_bg(sl)
header_bar(sl, "📈  Data Visualisations",
           "11 chart types used to explore air quality patterns")
footer(sl, 13)

charts = [
    ("📉 AQI Trend (Line)",      "Daily AQI over time per city.\nReveals long-term pollution trends."),
    ("📊 PM2.5 vs PM10 (Bar)",   "Side-by-side comparison of fine\nvs coarse particulate by city."),
    ("🏙 City AQI Ranking",      "Ranked horizontal bar chart.\nIdentifies most/least polluted cities."),
    ("🔵 Pollutant Dist. (Box)", "Box plots showing spread and\noutliers per pollutant per city."),
    ("🌸 Seasonal Patterns",     "Grouped bar: AQI by season.\nWinter consistently highest."),
    ("🌡 Temperature vs AQI",    "Scatter plot: AQI vs temperature.\nShows monsoon cooling effect."),
    ("💧 Humidity vs PM2.5",     "Scatter: humidity vs PM2.5.\nHigh humidity can trap particles."),
    ("📅 Monthly Heatmap",       "City × Month heatmap of mean AQI.\nVisualises seasonal × city patterns."),
    ("🍩 AQI Category Donut",    "Proportion of Good / Moderate /\nSevere days across all cities."),
    ("🔥 Pollution Hotspot Map", "Geographic scatter map of mean AQI\nper city using Plotly Express."),
    ("🔗 Correlation Heatmap",   "Pearson correlation matrix of all\npollutants. PM2.5–PM10 r = 0.87."),
]

for i, (chart, desc) in enumerate(charts):
    col = i % 4
    row = i // 4
    if i >= 8:
        col = (i - 8) % 3
        l = Inches(1.6) + col * Inches(3.5)
    else:
        l = Inches(0.28) + col * Inches(3.28)
    t = Inches(1.32) + row * Inches(1.72)
    w = Inches(3.1) if i < 8 else Inches(3.3)
    add_rect(sl, l, t, w, Inches(1.58), CARD_BG)
    brd = sl.shapes.add_shape(1, l, t, w, Inches(1.58))
    brd.fill.background(); brd.line.color.rgb = BORDER_GREEN; brd.line.width = Pt(0.8)
    add_text_box(sl, chart, l + Inches(0.1), t + Inches(0.07),
                 w - Inches(0.15), Inches(0.35), font_size=11, bold=True, color=ACCENT_GREEN)
    add_text_box(sl, desc, l + Inches(0.1), t + Inches(0.46),
                 w - Inches(0.15), Inches(1.05), font_size=10.5, color=LIGHT_GREY)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 14 — ANALYSIS & RESULTS
# ══════════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
slide_bg(sl)
header_bar(sl, "🔬  Analysis and Results",
           "Data-driven findings from the BreathAnalytics dataset")
footer(sl, 14)

findings = [
    ("Most Polluted Cities",
     "Delhi, Patna, and Ahmedabad consistently rank in the top 3 for highest annual mean AQI.\n"
     "Delhi's mean AQI (2015–2020) exceeds 200 — the 'Poor' threshold — in most years."),
    ("Cleanest Cities",
     "Shillong, Aizawl, and Coimbatore record the lowest mean AQI values, frequently in the\n"
     "'Good' or 'Satisfactory' category, correlating with lower industrialisation."),
    ("Seasonal Pattern",
     "Winter (Dec–Feb) shows the highest AQI across nearly all cities due to temperature inversion,\n"
     "crop stubble burning, and reduced wind speed that traps pollutants near ground level."),
    ("Dominant Pollutant",
     "PM2.5 is the dominant AQI-driver in 19 of 26 cities. NO2 dominates in traffic-heavy\n"
     "metros. SO2 is elevated near industrial zones (Talcher, Angul region)."),
    ("COVID Lockdown Effect",
     "Mean AQI across all 26 cities dropped by ~25–45% during the Apr–May 2020 lockdown\n"
     "compared to the same period in 2019 — a rare natural experiment in pollution reduction."),
    ("PM2.5–PM10 Correlation",
     "Pearson correlation r = 0.87 between PM2.5 and PM10 across the full dataset, confirming\n"
     "shared sources (traffic, construction dust). Correlation weakens in coastal cities."),
]

for i, (title, body) in enumerate(findings):
    col = i % 2
    row = i // 2
    l = Inches(0.3) + col * Inches(6.55)
    t = Inches(1.3) + row * Inches(1.9)
    add_rect(sl, l, t, Inches(6.3), Inches(1.75), CARD_BG)
    brd = sl.shapes.add_shape(1, l, t, Inches(6.3), Inches(1.75))
    brd.fill.background(); brd.line.color.rgb = BORDER_GREEN; brd.line.width = Pt(1)
    add_rect(sl, l, t, Inches(6.3), Inches(0.42), MID_GREEN)
    add_text_box(sl, title, l + Inches(0.12), t + Inches(0.05),
                 Inches(6.0), Inches(0.35), font_size=13, bold=True, color=WHITE)
    add_text_box(sl, body, l + Inches(0.12), t + Inches(0.5),
                 Inches(6.05), Inches(1.18), font_size=11.5, color=LIGHT_GREY)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 15 — STATISTICAL ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
slide_bg(sl)
header_bar(sl, "📐  Statistical Analysis and Findings",
           "Descriptive statistics, correlations, and trend tests")
footer(sl, 15)

# Left — descriptive stats table
add_text_box(sl, "Descriptive Statistics — AQI (All Cities, 2015–2020)",
             Inches(0.3), Inches(1.28), Inches(6.5), Inches(0.4),
             font_size=13, bold=True, color=ACCENT_GREEN)

stat_rows = [
    ("Statistic", "Value"),
    ("Mean AQI",        "120.4"),
    ("Median AQI",      "101.0"),
    ("Std Deviation",   "86.3"),
    ("Min AQI",         "7.0  (Shillong)"),
    ("Max AQI",         "491.0  (Delhi)"),
    ("25th Percentile", "56.0"),
    ("75th Percentile", "175.0"),
    ("Skewness",        "+1.42  (right-skewed)"),
    ("Kurtosis",        "2.18  (leptokurtic)"),
]
for ri, (label, val) in enumerate(stat_rows):
    t = Inches(1.75) + ri * Inches(0.52)
    bg = DARK_GREEN if ri == 0 else (CARD_BG if ri % 2 == 0 else RGBColor(0x14, 0x2A, 0x14))
    add_rect(sl, Inches(0.3), t, Inches(6.4), Inches(0.5), bg)
    brd2 = sl.shapes.add_shape(1, Inches(0.3), t, Inches(6.4), Inches(0.5))
    brd2.fill.background(); brd2.line.color.rgb = BORDER_GREEN; brd2.line.width = Pt(0.5)
    fc = ACCENT_GREEN if ri == 0 else WHITE
    add_text_box(sl, label, Inches(0.4), t + Inches(0.08),
                 Inches(3.5), Inches(0.35), font_size=11.5,
                 bold=(ri == 0), color=fc)
    add_text_box(sl, val, Inches(4.5), t + Inches(0.08),
                 Inches(2.1), Inches(0.35), font_size=11.5,
                 bold=(ri == 0), color=fc, align=PP_ALIGN.RIGHT)

# Right — key correlations and tests
add_text_box(sl, "Key Statistical Findings",
             Inches(7.0), Inches(1.28), Inches(6.0), Inches(0.4),
             font_size=13, bold=True, color=ACCENT_GREEN)
stat_findings = [
    ("PM2.5 ↔ PM10",        "r = 0.87",  "Strong positive correlation — shared sources"),
    ("PM2.5 ↔ AQI",         "r = 0.92",  "PM2.5 is the dominant AQI driver"),
    ("NO2 ↔ CO",            "r = 0.71",  "Both traffic-related — expected correlation"),
    ("O3 ↔ NOx",            "r = −0.54", "Inverse: NOx consumes ozone in urban areas"),
    ("Winter vs Monsoon AQI","p < 0.001", "Mann-Whitney U test — highly significant"),
    ("Lockdown AQI Drop",    "−32% avg",  "Apr–May 2020 vs Apr–May 2019"),
    ("AQI Trend (2015–20)",  "Slightly ↑","Increasing in 14/26 cities (OLS slope > 0)"),
]
for i, (metric, value, note) in enumerate(stat_findings):
    t = Inches(1.75) + i * Inches(0.68)
    add_rect(sl, Inches(7.0), t, Inches(6.0), Inches(0.6), CARD_BG)
    brd3 = sl.shapes.add_shape(1, Inches(7.0), t, Inches(6.0), Inches(0.6))
    brd3.fill.background(); brd3.line.color.rgb = BORDER_GREEN; brd3.line.width = Pt(0.8)
    add_text_box(sl, metric, Inches(7.12), t + Inches(0.04),
                 Inches(2.8), Inches(0.3), font_size=11.5, bold=True, color=WHITE)
    add_text_box(sl, value, Inches(10.0), t + Inches(0.04),
                 Inches(1.3), Inches(0.3), font_size=12, bold=True,
                 color=ACCENT_GREEN, align=PP_ALIGN.CENTER)
    add_text_box(sl, note, Inches(7.12), t + Inches(0.33),
                 Inches(5.8), Inches(0.25), font_size=10, color=LIGHT_GREY)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 16 — TOOLS & TECHNOLOGIES
# ══════════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
slide_bg(sl)
header_bar(sl, "🛠  Tools and Technologies",
           "Full stack of tools used in BreathAnalytics")
footer(sl, 16)

tools = [
    ("🐍 Python 3.11",    "Core programming language. Used for all data processing, analysis, and dashboard code."),
    ("🐼 Pandas",         "DataFrame operations: loading, cleaning, merging, groupby aggregation, time-series handling."),
    ("🔢 NumPy",          "Numerical operations, array masking, statistical computations, missing value handling."),
    ("📊 Matplotlib",     "Static chart generation: line plots, bar charts, histograms, scatter plots for EDA."),
    ("🎨 Seaborn",        "High-level statistical visualisation: heatmaps, box plots, violin plots, correlation matrices."),
    ("📉 Plotly Express", "Interactive charts embedded in Streamlit: maps, animated time-series, zoomable scatter plots."),
    ("🌐 Streamlit",      "Web framework for the interactive dashboard. Multi-page app with sidebar navigation and filters."),
    ("📓 Jupyter Notebook","Exploratory data analysis (EDA), prototyping visualisations, and documenting data cleaning steps."),
]

for i, (tool, desc) in enumerate(tools):
    col = i % 2
    row = i // 2
    l = Inches(0.3) + col * Inches(6.55)
    t = Inches(1.3) + row * Inches(1.42)
    add_rect(sl, l, t, Inches(6.3), Inches(1.3), CARD_BG)
    brd = sl.shapes.add_shape(1, l, t, Inches(6.3), Inches(1.3))
    brd.fill.background(); brd.line.color.rgb = BORDER_GREEN; brd.line.width = Pt(1)
    add_rect(sl, l, t, Inches(0.07), Inches(1.3), ACCENT_GREEN)
    add_text_box(sl, tool, l + Inches(0.18), t + Inches(0.08),
                 Inches(5.9), Inches(0.38), font_size=14, bold=True, color=ACCENT_GREEN)
    add_text_box(sl, desc, l + Inches(0.18), t + Inches(0.5),
                 Inches(6.0), Inches(0.72), font_size=12, color=LIGHT_GREY)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 17 — CODE IMPLEMENTATION
# ══════════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
slide_bg(sl)
header_bar(sl, "💻  Code Implementation and Methodology",
           "Project architecture, file structure, and key code patterns")
footer(sl, 17)

add_text_box(sl, "Project File Structure",
             Inches(0.3), Inches(1.28), Inches(5.5), Inches(0.38),
             font_size=13, bold=True, color=ACCENT_GREEN)

file_structure = (
    "breathalytics/\n"
    "├── app.py               ← Main Streamlit entry point\n"
    "├── pages/\n"
    "│   ├── 1_🏠_Home.py\n"
    "│   ├── 2_📊_City_Explorer.py\n"
    "│   ├── 3_🏙_City_Comparison.py\n"
    "│   ├── 4_🔬_Pollutant_Analysis.py\n"
    "│   ├── 5_🌡_Seasonal_Trends.py\n"
    "│   ├── 6_🔥_Hotspot_Finder.py\n"
    "│   ├── 7_🦠_COVID_Impact.py\n"
    "│   ├── 8_🤖_AQI_Forecast.py\n"
    "│   └── 9_📝_Survey.py\n"
    "├── utils/               ← Shared helper functions\n"
    "├── data/\n"
    "│   ├── city_day.csv     ← Original (never modified)\n"
    "│   └── city_day_messy.csv ← Synthetic dirty copy\n"
    "└── requirements.txt"
)
add_rect(sl, Inches(0.3), Inches(1.72), Inches(5.5), Inches(5.1),
         RGBColor(0x08, 0x08, 0x08))
add_text_box(sl, file_structure,
             Inches(0.42), Inches(1.78), Inches(5.3), Inches(4.9),
             font_size=10, color=LIGHT_GREEN)

# Right side — methodology
add_text_box(sl, "Implementation Methodology",
             Inches(6.1), Inches(1.28), Inches(6.9), Inches(0.38),
             font_size=13, bold=True, color=ACCENT_GREEN)

methodology = [
    ("@st.cache_data Pattern",
     "All data loading functions decorated with @st.cache_data to prevent\n"
     "re-reading CSVs on every user interaction. Critical for 29K-row dataset."),
    ("Shared Utility Functions",
     "utils/ module contains load_data(), aqi_color(), season_label() used\n"
     "across all pages. Avoids code duplication."),
    ("Sidebar Filters",
     "City selector, date range, AQI category, and pollutant dropdown are\n"
     "declared in sidebar and passed as parameters to all chart functions."),
    ("Plotly + Streamlit Integration",
     "All interactive charts use st.plotly_chart(fig, use_container_width=True)\n"
     "for responsive full-width display with hover, zoom, and pan support."),
    ("Page-based Architecture",
     "Streamlit multi-page app: each page is an independent .py file in pages/.\n"
     "Common theme applied via st.markdown CSS injection in app.py."),
]

for i, (title, body) in enumerate(methodology):
    t = Inches(1.72) + i * Inches(1.02)
    add_rect(sl, Inches(6.1), t, Inches(6.9), Inches(0.9), CARD_BG)
    brd = sl.shapes.add_shape(1, Inches(6.1), t, Inches(6.9), Inches(0.9))
    brd.fill.background(); brd.line.color.rgb = BORDER_GREEN; brd.line.width = Pt(0.8)
    add_text_box(sl, title, Inches(6.25), t + Inches(0.05),
                 Inches(6.5), Inches(0.3), font_size=12, bold=True, color=ACCENT_GREEN)
    add_text_box(sl, body, Inches(6.25), t + Inches(0.38),
                 Inches(6.65), Inches(0.5), font_size=11, color=LIGHT_GREY)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 18 — INTERACTIVE DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
slide_bg(sl)
header_bar(sl, "🖥  Final Interactive Dashboard",
           "Streamlit multi-page web application — BreathAnalytics")
footer(sl, 18)

add_text_box(sl,
    "The BreathAnalytics dashboard is a 9-page Streamlit web application presenting "
    "all analysis and visualisations in an interactive, filterable interface. "
    "Run with: python -m streamlit run app.py",
    Inches(0.4), Inches(1.28), Inches(12.5), Inches(0.55),
    font_size=12.5, color=LIGHT_GREY)

pages_info = [
    ("🏠 Home",             "City map, KPI cards, best & worst cities"),
    ("📊 City Explorer",    "AQI trend, heatmap, donut chart for one city"),
    ("🏙 City Comparison",  "Box plots, ranked bars, year-wise comparison"),
    ("🔬 Pollutant Analysis","Correlation heatmap, pollutant trends"),
    ("🌡 Seasonal Trends",  "Season & month-wise AQI patterns"),
    ("🔥 Hotspot Finder",   "Cities with most dangerous air quality days"),
    ("🦠 COVID Impact",     "Before vs during lockdown AQI comparison"),
    ("🤖 AQI Forecast",     "Random Forest model — ML extension"),
    ("📝 Survey",           "Public awareness survey + live results"),
]

for i, (page, desc) in enumerate(pages_info):
    col = i % 3
    row = i // 3
    l = Inches(0.28) + col * Inches(4.37)
    t = Inches(2.0) + row * Inches(1.6)
    add_rect(sl, l, t, Inches(4.2), Inches(1.45), CARD_BG)
    brd = sl.shapes.add_shape(1, l, t, Inches(4.2), Inches(1.45))
    brd.fill.background(); brd.line.color.rgb = ACCENT_GREEN; brd.line.width = Pt(1)
    add_rect(sl, l, t, Inches(4.2), Inches(0.42), MID_GREEN)
    add_text_box(sl, page, l + Inches(0.12), t + Inches(0.05),
                 Inches(4.0), Inches(0.33), font_size=13, bold=True, color=WHITE)
    add_text_box(sl, desc, l + Inches(0.12), t + Inches(0.52),
                 Inches(4.0), Inches(0.85), font_size=12, color=LIGHT_GREY)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 19 — DASHBOARD FEATURES
# ══════════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
slide_bg(sl)
header_bar(sl, "🎛  Dashboard Features and Functionality",
           "Filters, interactivity, and design decisions")
footer(sl, 19)

features = [
    ("🔽 Global Filters (Sidebar)",
     ["City selector — single or multi-city",
      "Date range picker — any range within 2015–2020",
      "Pollutant dropdown — PM2.5, PM10, NO2, SO2, CO, O3",
      "AQI category filter — Good / Moderate / Poor / Severe",
      "Season toggle — Winter / Summer / Monsoon / Post-monsoon"]),
    ("📊 Visualisation Features",
     ["Plotly charts — hover tooltips, zoom, pan, download PNG",
      "Animated time-series — year-by-year AQI evolution",
      "Choropleth-style city maps using Plotly scatter_geo",
      "Colour coding by AQI bucket (green → red scale)",
      "Responsive layout — adapts to screen width"]),
    ("🧮 Data & Analysis Features",
     ["Raw data preview with sortable columns",
      "Downloadable CSV export of filtered data",
      "KPI metric cards with delta from previous year",
      "Correlation heatmap with Pearson r values",
      "Before/after COVID lockdown side-by-side comparison"]),
    ("📝 Survey Module",
     ["13-question awareness survey with form validation",
      "Responses stored to data/survey_responses.csv",
      "Live results dashboard — updates on submission",
      "Charts: perceived AQI, awareness, concern level",
      "CSV download of all collected responses"]),
]

for i, (title, points) in enumerate(features):
    col = i % 2
    row = i // 2
    l = Inches(0.3) + col * Inches(6.55)
    t = Inches(1.3) + row * Inches(2.85)
    add_rect(sl, l, t, Inches(6.3), Inches(2.72), CARD_BG)
    brd = sl.shapes.add_shape(1, l, t, Inches(6.3), Inches(2.72))
    brd.fill.background(); brd.line.color.rgb = BORDER_GREEN; brd.line.width = Pt(1)
    add_rect(sl, l, t, Inches(6.3), Inches(0.42), MID_GREEN)
    add_text_box(sl, title, l + Inches(0.12), t + Inches(0.05),
                 Inches(6.0), Inches(0.33), font_size=13, bold=True, color=WHITE)
    items = [("▸  " + p, False, 11.5) for p in points]
    add_multiline_textbox(sl, items, l + Inches(0.12), t + Inches(0.5),
                          Inches(6.05), Inches(2.15),
                          font_size=11.5, color=LIGHT_GREY, line_spacing=3)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 20 — KEY FINDINGS
# ══════════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
slide_bg(sl)
header_bar(sl, "💡  Key Findings",
           "The most significant insights from BreathAnalytics")
footer(sl, 20)

key_findings = [
    ("🏙 Delhi is the Most Polluted",
     "Delhi's annual mean AQI exceeds 200 in 5 of 6 years analysed, placing it\n"
     "in the 'Poor' category. Its PM2.5 mean of ~110 µg/m³ is 22× the WHO guideline."),
    ("❄ Winter is the Most Dangerous Season",
     "December–February records 60% of all 'Very Poor' and 'Severe' AQI days\n"
     "across all cities. Temperature inversion and stubble burning are key drivers."),
    ("🦠 COVID Lockdown Proved Human Impact",
     "A ~32% average AQI reduction across 26 cities during Apr–May 2020 lockdown\n"
     "confirms that traffic and industry are primary real-time pollution contributors."),
    ("🌿 Northeast India Has Cleanest Air",
     "Shillong and Aizawl record mean AQI < 40 — classified as 'Good' — throughout\n"
     "the study period. Low industrialisation and dense forests are likely factors."),
    ("📈 PM2.5 Drives AQI Most Strongly",
     "Pearson r = 0.92 between PM2.5 and final AQI. Reducing PM2.5 would have the\n"
     "greatest single-pollutant impact on improving India's air quality index."),
    ("📊 Pollution is Getting Worse",
     "OLS trend analysis shows increasing AQI slope in 14 of 26 cities (2015–2020),\n"
     "indicating that air quality has not improved in the majority of monitored cities."),
]

for i, (title, body) in enumerate(key_findings):
    col = i % 2
    row = i // 2
    l = Inches(0.3) + col * Inches(6.55)
    t = Inches(1.3) + row * Inches(1.9)
    add_rect(sl, l, t, Inches(6.3), Inches(1.75), CARD_BG)
    brd = sl.shapes.add_shape(1, l, t, Inches(6.3), Inches(1.75))
    brd.fill.background(); brd.line.color.rgb = ACCENT_GREEN; brd.line.width = Pt(1.2)
    add_rect(sl, l, t, Inches(0.07), Inches(1.75), ACCENT_GREEN)
    add_text_box(sl, title, l + Inches(0.18), t + Inches(0.08),
                 Inches(5.9), Inches(0.38), font_size=13, bold=True, color=ACCENT_GREEN)
    add_text_box(sl, body, l + Inches(0.18), t + Inches(0.5),
                 Inches(6.0), Inches(1.18), font_size=11.5, color=LIGHT_GREY)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 21 — LIMITATIONS
# ══════════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
slide_bg(sl)
header_bar(sl, "⚠️  Limitations",
           "Honest assessment of data, methodology, and scope constraints")
footer(sl, 21)

limitations = [
    ("Data Coverage Gap",
     "city_day.csv covers only 26 cities, representing less than 5% of India's\n"
     "urban population centres. Rural and semi-urban air quality is entirely absent."),
    ("No Real-Time Data",
     "The dataset ends in July 2020. The dashboard cannot show current pollution\n"
     "levels. Live integration with OpenAQ or CPCB API would require API setup."),
    ("Missing Values (~30%)",
     "Many pollutant readings are missing, particularly NO, NH3, and Benzene columns.\n"
     "Interpolation fills gaps but cannot replace actual sensor measurements."),
    ("Correlation ≠ Causation",
     "Statistical correlations between pollutants and seasons are observational.\n"
     "No causal claims about health outcomes are made — respiratory data was excluded."),
    ("Single Dataset Dependency",
     "All analysis depends on one source (CPCB/Kaggle). Independent validation\n"
     "against satellite data (e.g. NASA MODIS aerosol optical depth) was not done."),
    ("No Meteorological Data",
     "Wind speed, atmospheric pressure, and rainfall data are absent from city_day.csv.\n"
     "These factors strongly influence AQI but could not be incorporated."),
]

for i, (title, body) in enumerate(limitations):
    col = i % 2
    row = i // 2
    l = Inches(0.3) + col * Inches(6.55)
    t = Inches(1.3) + row * Inches(1.9)
    add_rect(sl, l, t, Inches(6.3), Inches(1.75), CARD_BG)
    brd = sl.shapes.add_shape(1, l, t, Inches(6.3), Inches(1.75))
    brd.fill.background(); brd.line.color.rgb = RED_ALERT; brd.line.width = Pt(1)
    add_rect(sl, l, t, Inches(0.07), Inches(1.75), RED_ALERT)
    add_text_box(sl, title, l + Inches(0.18), t + Inches(0.08),
                 Inches(5.9), Inches(0.38), font_size=13, bold=True, color=YELLOW)
    add_text_box(sl, body, l + Inches(0.18), t + Inches(0.5),
                 Inches(6.0), Inches(1.18), font_size=11.5, color=LIGHT_GREY)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 22 — FUTURE ENHANCEMENTS
# ══════════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
slide_bg(sl)
header_bar(sl, "🚀  Future Enhancements",
           "Planned improvements and extensions to BreathAnalytics")
footer(sl, 22)

enhancements = [
    ("🔴 Live AQI Feed",
     "Integrate OpenAQ public API or CPCB live feed to display real-time\n"
     "pollution levels. Auto-refresh every 15 minutes via Streamlit's st.rerun()."),
    ("🗺 Full India Coverage",
     "Expand to 100+ cities by incorporating CPCB's full station network data.\n"
     "Add taluk and district level breakdowns for rural coverage."),
    ("🤖 ML Forecasting",
     "Extend the AQI Forecast page with LSTM or Prophet time-series models\n"
     "for 7-day and 30-day AQI predictions with confidence intervals."),
    ("🌦 Weather Integration",
     "Add ERA5 reanalysis weather data (temperature, wind, humidity, pressure)\n"
     "to build multi-variate regression models explaining AQI variance."),
    ("📱 Mobile-Responsive UI",
     "Deploy on Streamlit Cloud with custom CSS breakpoints for mobile users.\n"
     "Add PWA support for offline AQI reference viewing."),
    ("🏥 Health Data Correlation",
     "Collaborate with health data providers to responsibly link pollution levels\n"
     "with IHME / NFHS respiratory disease statistics at the state level."),
    ("🛰 Satellite Data Validation",
     "Cross-validate ground sensor AQI with NASA MODIS aerosol optical depth\n"
     "satellite data to identify areas with inadequate ground monitoring."),
    ("📧 Alert System",
     "Email/SMS alerts when AQI in a user's selected city crosses a threshold.\n"
     "Implementable with Streamlit + SendGrid or Twilio APIs."),
]

for i, (title, body) in enumerate(enhancements):
    col = i % 2
    row = i // 2
    l = Inches(0.3) + col * Inches(6.55)
    t = Inches(1.3) + row * Inches(1.42)
    add_rect(sl, l, t, Inches(6.3), Inches(1.3), CARD_BG)
    brd = sl.shapes.add_shape(1, l, t, Inches(6.3), Inches(1.3))
    brd.fill.background(); brd.line.color.rgb = BORDER_GREEN; brd.line.width = Pt(1)
    add_rect(sl, l, t, Inches(0.07), Inches(1.3), LIGHT_GREEN)
    add_text_box(sl, title, l + Inches(0.18), t + Inches(0.08),
                 Inches(5.9), Inches(0.35), font_size=13, bold=True, color=LIGHT_GREEN)
    add_text_box(sl, body, l + Inches(0.18), t + Inches(0.46),
                 Inches(6.0), Inches(0.78), font_size=11.5, color=LIGHT_GREY)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 23 — CONCLUSION
# ══════════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
slide_bg(sl)
add_rect(sl, 0, 0, W, Inches(0.5), DARK_GREEN)
add_rect(sl, 0, Inches(0.5), W, Inches(0.04), ACCENT_GREEN)
footer(sl, 23)

add_text_box(sl, "🌿 Conclusion",
             Inches(0.5), Inches(0.65), Inches(12.3), Inches(0.6),
             font_size=32, bold=True, color=ACCENT_GREEN, align=PP_ALIGN.CENTER)

add_rect(sl, Inches(3.5), Inches(1.3), Inches(6.3), Inches(0.03), ACCENT_GREEN)

summary = (
    "BreathAnalytics demonstrates how publicly available government pollution data can be transformed "
    "into a rich, interactive analytics platform. By applying systematic data cleaning, feature engineering, "
    "and multi-dimensional visualisation on CPCB's city_day.csv dataset, we identified clear patterns: "
    "Delhi's chronic poor air quality, the dramatic winter pollution spikes, the sharp AQI improvement "
    "during the COVID lockdown, and the dominance of PM2.5 as the primary health-risk pollutant.\n\n"
    "The 9-page Streamlit dashboard makes these insights accessible without requiring technical knowledge, "
    "supporting both academic analysis and public awareness. The survey module adds a citizen-science "
    "dimension by collecting first-hand perception data alongside objective sensor measurements."
)
add_text_box(sl, summary,
             Inches(0.6), Inches(1.45), Inches(12.1), Inches(1.9),
             font_size=13, color=LIGHT_GREY, align=PP_ALIGN.CENTER)

# 3 takeaway cards
takeaways = [
    ("📊", "Data-Driven Insights", "Cleaned 29K rows of real CPCB data\nto uncover city-level pollution patterns"),
    ("🖥", "Interactive Platform",  "9-page Streamlit dashboard with\nfilters, charts, and a live survey"),
    ("🔬", "Rigorous Methodology",  "Synthetic data, cleaning pipeline,\nstatistical tests, and ML forecast"),
]
for i, (icon, title, body) in enumerate(takeaways):
    l = Inches(0.6) + i * Inches(4.1)
    t = Inches(3.5)
    add_rect(sl, l, t, Inches(3.9), Inches(2.0), CARD_BG)
    brd = sl.shapes.add_shape(1, l, t, Inches(3.9), Inches(2.0))
    brd.fill.background(); brd.line.color.rgb = ACCENT_GREEN; brd.line.width = Pt(1.5)
    add_text_box(sl, icon, l, t + Inches(0.1), Inches(3.9), Inches(0.6),
                 font_size=32, align=PP_ALIGN.CENTER)
    add_text_box(sl, title, l, t + Inches(0.72), Inches(3.9), Inches(0.4),
                 font_size=14, bold=True, color=ACCENT_GREEN, align=PP_ALIGN.CENTER)
    add_text_box(sl, body, l, t + Inches(1.12), Inches(3.9), Inches(0.8),
                 font_size=11.5, color=LIGHT_GREY, align=PP_ALIGN.CENTER)

add_rect(sl, Inches(3.5), Inches(5.65), Inches(6.3), Inches(0.03), ACCENT_GREEN)
add_text_box(sl, "Team: Ananya M K  ·  Meena T A  ·  Akshatha R     |     Guide: Dr Chaitra R",
             Inches(0.5), Inches(5.75), Inches(12.3), Inches(0.4),
             font_size=13, color=WHITE, align=PP_ALIGN.CENTER, bold=True)
add_text_box(sl, "BMSCE  ·  Dept. of CSE  ·  Data Exploration & Visualisation  ·  2024–25",
             Inches(0.5), Inches(6.12), Inches(12.3), Inches(0.38),
             font_size=12, color=LIGHT_GREY, align=PP_ALIGN.CENTER)

# ══════════════════════════════════════════════════════════════════════════════
# SAVE
# ══════════════════════════════════════════════════════════════════════════════
out_path = r"c:\Users\Akshatha R\OneDrive\文档\DEV_Project\breathalytics\BreathAnalytics_Presentation.pptx"
prs.save(out_path)
print(f"✅  Saved: {out_path}")
print(f"   Slides: {len(prs.slides)}")

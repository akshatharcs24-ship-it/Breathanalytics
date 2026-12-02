"""
theme.py
Shared visual design system, glassmorphism components, and Plotly styling for BreathAnalytics.
"""

import os
import base64
import streamlit as st

LOGO_PATH = os.path.join(os.path.dirname(__file__), "..", "assets", "logo.svg")

PALETTE = {
    "bg": "#080d0b",
    "surface": "#0f1914",
    "surface_alt": "#14241c",
    "border": "rgba(74, 222, 128, 0.18)",
    "border_strong": "rgba(74, 222, 128, 0.38)",
    "primary": "#34d399",
    "primary_bright": "#6ee7b7",
    "text": "#ecfdf5",
    "muted": "#94a3b8",
}


def _logo_data_uri() -> str:
    if os.path.exists(LOGO_PATH):
        with open(LOGO_PATH, "rb") as f:
            encoded = base64.b64encode(f.read()).decode("utf-8")
        return f"data:image/svg+xml;base64,{encoded}"
    return ""


def apply_theme(active_subtitle: str = "Air Quality Intelligence · India (2015–2020)") -> None:
    """Inject global CSS for a cohesive, modern dark-emerald web dashboard look."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap');

        :root {
            --bg-main: #080d0b;
            --bg-surface: rgba(16, 28, 22, 0.78);
            --bg-surface-solid: #101c16;
            --border-subtle: rgba(74, 222, 128, 0.16);
            --border-glow: rgba(52, 211, 153, 0.42);
            --accent: #34d399;
            --accent-2: #6ee7b7;
            --text-main: #ecfdf5;
            --text-muted: #9ca3af;
        }

        html, body, [class*="css"] {
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        }

        /* Background with subtle ambient radial glow */
        .stApp {
            background:
                radial-gradient(circle at 12% 8%, rgba(16, 185, 129, 0.12) 0%, transparent 38%),
                radial-gradient(circle at 88% 15%, rgba(52, 211, 153, 0.08) 0%, transparent 32%),
                linear-gradient(180deg, #070b09 0%, #0a110e 100%);
            color: var(--text-main);
        }

        /* Reduce excessive top padding while keeping clean breathing room */
        .block-container {
            padding-top: 2rem;
            padding-bottom: 3rem;
            max-width: 1340px;
        }

        /* Sidebar styling */
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #09140f 0%, #0d1d15 60%, #0a1510 100%);
            border-right: 1px solid var(--border-subtle);
        }
        [data-testid="stSidebar"] * {
            color: #d1fae5;
        }
        [data-testid="stSidebarNav"] a {
            border-radius: 10px;
            margin: 2px 8px;
            transition: all 0.2s ease;
        }
        [data-testid="stSidebarNav"] a:hover {
            background: rgba(52, 211, 153, 0.12);
        }
        [data-testid="stSidebarNav"] a[aria-current="page"],
        [data-testid="stSidebarNav"] .stPageLink[aria-selected="true"] {
            background: linear-gradient(90deg, rgba(16, 185, 129, 0.28), rgba(16, 185, 129, 0.08));
            border-left: 3px solid #34d399;
            font-weight: 700;
        }

        /* Typography */
        h1, h2, h3 {
            color: #ecfdf5 !important;
            letter-spacing: -0.02em;
        }
        h1 { font-weight: 800 !important; }
        h2, h3 { font-weight: 700 !important; }

        /* Hero Banner */
        .hero-box {
            position: relative;
            background: linear-gradient(135deg, rgba(16, 42, 29, 0.92) 0%, rgba(10, 22, 16, 0.96) 100%);
            border: 1px solid rgba(52, 211, 153, 0.28);
            border-radius: 22px;
            padding: 36px 40px;
            margin-bottom: 24px;
            box-shadow: 0 20px 50px rgba(0, 0, 0, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.06);
            overflow: hidden;
        }
        .hero-pill {
            display: inline-flex;
            align-items: center;
            gap: 8px;
            padding: 6px 14px;
            border-radius: 999px;
            background: rgba(52, 211, 153, 0.14);
            border: 1px solid rgba(52, 211, 153, 0.35);
            color: #6ee7b7;
            font-size: 0.78rem;
            font-weight: 600;
            letter-spacing: 0.04em;
            text-transform: uppercase;
            margin-bottom: 14px;
        }
        .hero-title {
            font-size: clamp(2.1rem, 4vw, 3.3rem);
            font-weight: 800;
            line-height: 1.1;
            margin: 0 0 10px 0;
            background: linear-gradient(135deg, #ffffff 0%, #a7f3d0 55%, #34d399 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .hero-subtitle {
            color: #cbd5e1;
            font-size: 1.06rem;
            line-height: 1.6;
            max-width: 780px;
            margin: 0;
        }

        /* Page Header (for inner pages) */
        .page-banner {
            background: linear-gradient(135deg, rgba(16, 36, 26, 0.88), rgba(10, 19, 15, 0.92));
            border: 1px solid var(--border-subtle);
            border-radius: 18px;
            padding: 22px 28px;
            margin-bottom: 22px;
        }
        .page-banner h1 {
            margin: 0 0 6px 0 !important;
            font-size: 2rem !important;
        }
        .page-banner p {
            margin: 0;
            color: #9ca3af;
            font-size: 0.98rem;
        }

        /* Glass KPI Cards */
        .kpi-card {
            background: var(--bg-surface);
            backdrop-filter: blur(10px);
            border: 1px solid var(--border-subtle);
            border-radius: 16px;
            padding: 20px 18px;
            text-align: left;
            transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
            height: 100%;
        }
        .kpi-card:hover {
            transform: translateY(-2px);
            border-color: var(--border-glow);
            box-shadow: 0 10px 28px rgba(16, 185, 129, 0.12);
        }
        .kpi-icon {
            font-size: 1.25rem;
            margin-bottom: 6px;
        }
        .kpi-value {
            font-family: 'JetBrains Mono', monospace;
            font-size: 1.95rem;
            font-weight: 700;
            color: #6ee7b7;
            line-height: 1.15;
        }
        .kpi-label {
            font-size: 0.82rem;
            color: #9ca3af;
            margin-top: 6px;
            font-weight: 500;
            text-transform: uppercase;
            letter-spacing: 0.04em;
        }
        .kpi-sub {
            font-size: 0.78rem;
            color: #64748b;
            margin-top: 4px;
        }

        /* Navigation feature cards */
        .nav-card {
            background: rgba(15, 27, 21, 0.82);
            border: 1px solid var(--border-subtle);
            border-radius: 16px;
            padding: 18px 18px 14px 18px;
            margin-bottom: 8px;
            transition: border-color 0.2s ease, transform 0.2s ease;
            min-height: 122px;
        }
        .nav-card:hover {
            border-color: var(--border-glow);
            transform: translateY(-2px);
        }
        .nav-card-title {
            font-size: 1.05rem;
            font-weight: 700;
            color: #ecfdf5;
            margin-bottom: 6px;
        }
        .nav-card-desc {
            font-size: 0.87rem;
            color: #9ca3af;
            line-height: 1.45;
        }

        /* Section headers & badges */
        .section-heading {
            font-size: 1.3rem;
            font-weight: 700;
            color: #ecfdf5;
            margin: 12px 0 14px 0;
            display: flex;
            align-items: center;
            gap: 8px;
        }
        .aqi-badge {
            display: inline-block;
            padding: 5px 14px;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 700;
            margin: 3px 4px 3px 0;
            letter-spacing: 0.02em;
        }

        /* Buttons & Page links */
        div.stButton > button,
        [data-testid="stDownloadButton"] > button,
        [data-testid="stFormSubmitButton"] > button {
            background: linear-gradient(135deg, #059669, #10b981) !important;
            color: #042f2e !important;
            font-weight: 700 !important;
            border: none !important;
            border-radius: 10px !important;
            padding: 0.55rem 1.1rem !important;
            transition: filter 0.2s ease, transform 0.15s ease !important;
        }
        div.stButton > button:hover,
        [data-testid="stDownloadButton"] > button:hover,
        [data-testid="stFormSubmitButton"] > button:hover {
            filter: brightness(1.1);
            transform: translateY(-1px);
        }

        /* Streamlit native metrics & tabs */
        [data-testid="stMetric"] {
            background: var(--bg-surface);
            border: 1px solid var(--border-subtle);
            border-radius: 14px;
            padding: 14px 16px;
        }
        [data-testid="stMetricLabel"] { color: #9ca3af !important; }
        [data-testid="stMetricValue"] {
            color: #6ee7b7 !important;
            font-family: 'JetBrains Mono', monospace;
        }
        .stTabs [data-baseweb="tab-list"] {
            gap: 8px;
            background: rgba(15, 27, 21, 0.7);
            padding: 6px;
            border-radius: 12px;
            border: 1px solid var(--border-subtle);
        }
        .stTabs [data-baseweb="tab"] {
            border-radius: 8px;
            color: #9ca3af;
            font-weight: 600;
        }
        .stTabs [aria-selected="true"] {
            background: rgba(16, 185, 129, 0.22) !important;
            color: #6ee7b7 !important;
        }

        /* Divider & footer */
        hr {
            border-color: rgba(74, 222, 128, 0.14) !important;
        }
        .footer-note {
            text-align: center;
            color: #64748b;
            font-size: 0.85rem;
            padding: 18px 0 6px 0;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar_brand(subtitle: str = "India AQI Analytics") -> None:
    """Render a consistent branded header in the Streamlit sidebar."""
    logo_uri = _logo_data_uri()
    logo_html = (
        f'<img src="{logo_uri}" width="44" height="44" style="border-radius:10px;" />'
        if logo_uri
        else '<span style="font-size:1.8rem;">🌿</span>'
    )
    st.markdown(
        f"""
        <div style="display:flex;align-items:center;gap:12px;padding:4px 0 10px 0;">
            {logo_html}
            <div>
                <div style="font-size:1.15rem;font-weight:800;color:#ecfdf5;line-height:1.1;">BreathAnalytics</div>
                <div style="font-size:0.75rem;color:#6ee7b7;margin-top:2px;">{subtitle}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("---")


def render_page_banner(title: str, subtitle: str, badge: str = "") -> None:
    """Render a sleek top banner for inner dashboard pages."""
    badge_html = f'<div class="hero-pill">{badge}</div>' if badge else ""
    st.markdown(
        f"""
        <div class="page-banner">
            {badge_html}
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def style_plotly(fig, height: int | None = None):
    """Apply consistent transparent dark-emerald chart styling."""
    layout_kwargs = dict(
        template="plotly_dark",
        paper_bgcolor="rgba(15, 25, 20, 0.55)",
        plot_bgcolor="rgba(8, 13, 11, 0.65)",
        font=dict(family="Plus Jakarta Sans, sans-serif", color="#d1fae5"),
        title_font=dict(size=17, color="#ecfdf5"),
        margin=dict(l=20, r=20, t=54, b=24),
        xaxis=dict(gridcolor="rgba(148, 163, 184, 0.10)"),
        yaxis=dict(gridcolor="rgba(148, 163, 184, 0.10)"),
    )
    if height is not None:
        layout_kwargs["height"] = height
    fig.update_layout(**layout_kwargs)
    return fig

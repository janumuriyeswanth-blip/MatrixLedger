"""Design system and theme helpers for Light & Dark modes.

Provides cohesive CSS tokens, reusable card/header components, and synchronized
Plotly / Matplotlib styling.
"""

from __future__ import annotations

import streamlit as st
import plotly.graph_objects as go


def get_palette(theme: str = "light") -> dict:
    """Return color tokens for the active theme."""
    if theme == "dark":
        return {
            "bg": "#0B1120",
            "surface": "#111827",
            "surface_alt": "#162033",
            "border": "#1F2937",
            "border_strong": "#334155",
            "text": "#F8FAFC",
            "text_muted": "#94A3B8",
            "primary": "#60A5FA",
            "primary_soft": "rgba(96, 165, 250, 0.14)",
            "accent": "#818CF8",
            "income": "#34D399",
            "income_soft": "rgba(52, 211, 153, 0.14)",
            "expense": "#FB7185",
            "expense_soft": "rgba(251, 113, 133, 0.14)",
            "savings": "#60A5FA",
            "savings_soft": "rgba(96, 165, 250, 0.14)",
            "amber": "#FBBF24",
            "amber_soft": "rgba(251, 191, 36, 0.14)",
            "shadow": "0 4px 20px rgba(0, 0, 0, 0.35)",
            "grid": "rgba(148, 163, 184, 0.14)",
            "chart_colors": ["#60A5FA", "#34D399", "#FBBF24", "#FB7185", "#A78BFA", "#2DD4BF"],
            "plotly_template": "plotly_dark",
        }
    return {
        "bg": "#FFFFFF",
        "surface": "#FFFFFF",
        "surface_alt": "#F8FAFC",
        "border": "#E2E8F0",
        "border_strong": "#CBD5E1",
        "text": "#0F172A",
        "text_muted": "#475569",
        "primary": "#1D4ED8",
        "primary_soft": "#EFF6FF",
        "accent": "#2563EB",
        "income": "#1D4ED8",
        "income_soft": "#EFF6FF",
        "expense": "#64748B",
        "expense_soft": "#F1F5F9",
        "savings": "#2563EB",
        "savings_soft": "#EFF6FF",
        "amber": "#0369A1",
        "amber_soft": "#F0F9FF",
        "shadow": "0 1px 3px rgba(15, 23, 42, 0.05)",
        "grid": "rgba(148, 163, 184, 0.22)",
        "chart_colors": ["#1D4ED8", "#2563EB", "#3B82F6", "#60A5FA", "#93C5FD", "#CBD5E1"],
        "plotly_template": "plotly_white",
    }


def inject_theme_css(theme: str = "light") -> dict:
    """Inject premium fintech CSS styling for the chosen theme and return palette."""
    p = get_palette(theme)
    css = f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

    :root {{
        --bg: {p['bg']};
        --surface: {p['surface']};
        --surface-alt: {p['surface_alt']};
        --border: {p['border']};
        --border-strong: {p['border_strong']};
        --text: {p['text']};
        --text-muted: {p['text_muted']};
        --primary: {p['primary']};
        --primary-soft: {p['primary_soft']};
        --accent: {p['accent']};
        --income: {p['income']};
        --income-soft: {p['income_soft']};
        --expense: {p['expense']};
        --expense-soft: {p['expense_soft']};
        --savings: {p['savings']};
        --savings-soft: {p['savings_soft']};
        --amber: {p['amber']};
        --amber-soft: {p['amber_soft']};
        --shadow: {p['shadow']};
    }}

    html, body, [class*="css"] {{
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }}

    .stApp {{
        background-color: var(--bg);
        color: var(--text);
    }}

    /* Reduce excessive top whitespace */
    .block-container {{
        padding-top: 1.15rem !important;
        padding-bottom: 2.5rem !important;
        max-width: 1360px;
    }}

    /* Seamless top header bar */
    header[data-testid="stHeader"] {{
        background: transparent !important;
    }}

    /* Sidebar polish */
    section[data-testid="stSidebar"] {{
        background-color: var(--surface) !important;
        border-right: 1px solid var(--border);
    }}
    section[data-testid="stSidebar"] * {{
        color: var(--text);
    }}
    section[data-testid="stSidebar"] .stRadio > div {{
        gap: 0.22rem;
    }}
    section[data-testid="stSidebar"] .stRadio label {{
        padding: 0.56rem 0.85rem;
        border-radius: 10px;
        transition: all 0.16s ease;
        border: 1px solid transparent;
        cursor: pointer;
        font-weight: 500;
        font-size: 0.9rem;
    }}
    section[data-testid="stSidebar"] .stRadio label:hover {{
        background: var(--surface-alt);
        border-color: var(--border);
        transform: translateX(2px);
    }}
    section[data-testid="stSidebar"] .stRadio label:has(input:checked) {{
        background: var(--primary-soft) !important;
        border-color: var(--primary) !important;
        color: var(--primary) !important;
        font-weight: 700 !important;
    }}
    section[data-testid="stSidebar"] .stRadio label:has(input:checked) p,
    section[data-testid="stSidebar"] .stRadio label:has(input:checked) span {{
        color: var(--primary) !important;
    }}
    section[data-testid="stSidebar"] [data-baseweb="radio"] > div:first-child {{
        display: none;
    }}
    /* Clean full-width left-aligned sidebar navigation buttons */
    section[data-testid="stSidebar"] .stButton > button {{
        justify-content: flex-start !important;
        text-align: left !important;
        padding: 0.56rem 0.9rem !important;
        border-radius: 10px !important;
        font-size: 0.9rem !important;
        font-weight: 500 !important;
        margin-bottom: 0.12rem !important;
        border: 1px solid transparent !important;
        background: transparent !important;
        color: var(--text) !important;
        box-shadow: none !important;
    }}
    section[data-testid="stSidebar"] .stButton > button:hover {{
        background: var(--surface-alt) !important;
        border-color: var(--border) !important;
    }}
    section[data-testid="stSidebar"] .stButton > button[kind="primary"] {{
        background: var(--primary-soft) !important;
        border: 1px solid var(--primary) !important;
        color: var(--primary) !important;
        font-weight: 700 !important;
    }}
    section[data-testid="stSidebar"] .stButton > button[kind="primary"] p,
    section[data-testid="stSidebar"] .stButton > button[kind="primary"] span {{
        color: var(--primary) !important;
    }}

    /* Input, Selectbox & Expander theming (fixes dark-mode contrast) */
    [data-baseweb="select"] > div,
    [data-baseweb="input"] > div,
    input, textarea {{
        background-color: var(--surface) !important;
        border-color: var(--border-strong) !important;
        color: var(--text) !important;
        border-radius: 10px !important;
    }}
    [data-baseweb="popover"] {{
        background-color: var(--surface) !important;
        border: 1px solid var(--border-strong) !important;
        color: var(--text) !important;
    }}
    details[data-testid="stExpander"] {{
        background-color: var(--surface) !important;
        border: 1px solid var(--border) !important;
        border-radius: 12px !important;
    }}
    details[data-testid="stExpander"] summary {{
        font-weight: 600;
    }}

    /* Elevated bordered containers (Executive Cards) */
    [data-testid="stVerticalBlockBorderWrapper"] {{
        background-color: var(--surface) !important;
        border: 1px solid var(--border) !important;
        border-radius: 14px !important;
        box-shadow: var(--shadow) !important;
        padding: 0.95rem 1.15rem !important;
    }}

    /* Executive divider */
    hr {{
        border-color: var(--border) !important;
        margin: 0.85rem 0 !important;
    }}

    /* Section header utility */
    .exec-section-title {{
        font-size: 1.06rem;
        font-weight: 700;
        color: var(--text) !important;
        letter-spacing: -0.015em;
        margin: 0.35rem 0 0.1rem 0;
    }}
    .exec-section-sub {{
        font-size: 0.82rem;
        color: var(--text-muted) !important;
        margin: 0 0 0.65rem 0;
    }}

    /* Headers & text */
    h1, h2, h3, h4 {{
        color: var(--text) !important;
        letter-spacing: -0.02em;
    }}
    p, span, label, li {{
        color: var(--text);
    }}
    .stCaption, [data-testid="stCaptionContainer"] p {{
        color: var(--text-muted) !important;
    }}

    /* Brand mark in sidebar */
    .brand-box {{
        display: flex;
        align-items: center;
        gap: 0.7rem;
        padding: 0.4rem 0.25rem 0.9rem 0.25rem;
        border-bottom: 1px solid var(--border);
        margin-bottom: 0.9rem;
    }}
    .brand-icon {{
        width: 38px;
        height: 38px;
        border-radius: 10px;
        background: #1D4ED8;
        display: flex;
        align-items: center;
        justify-content: center;
        color: #FFFFFF !important;
        font-weight: 800;
        font-size: 1.05rem;
        box-shadow: 0 2px 8px rgba(29, 78, 216, 0.25);
        flex-shrink: 0;
    }}
    .brand-title {{
        font-weight: 700;
        font-size: 1.02rem;
        line-height: 1.2;
        color: var(--text) !important;
    }}
    .brand-sub {{
        font-size: 0.72rem;
        color: var(--text-muted) !important;
        font-weight: 500;
    }}

    /* Hero banner */
    .hero-card {{
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 16px;
        padding: 1.5rem 1.75rem;
        box-shadow: var(--shadow);
        margin-bottom: 1.2rem;
        position: relative;
        overflow: hidden;
    }}
    .hero-card::before {{
        content: "";
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 3px;
        background: #1D4ED8;
    }}
    .hero-badge {{
        display: inline-block;
        padding: 0.22rem 0.65rem;
        border-radius: 999px;
        background: var(--primary-soft);
        color: var(--primary) !important;
        font-size: 0.73rem;
        font-weight: 600;
        letter-spacing: 0.02em;
        margin-bottom: 0.55rem;
    }}
    .hero-title {{
        font-size: 1.72rem;
        font-weight: 800;
        color: var(--text) !important;
        margin: 0 0 0.35rem 0;
        letter-spacing: -0.025em;
    }}
    .hero-desc {{
        font-size: 0.94rem;
        color: var(--text-muted) !important;
        margin: 0;
        max-width: 780px;
        line-height: 1.5;
    }}

    /* KPI Summary Cards */
    .kpi-card {{
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 14px;
        padding: 1.15rem 1.25rem;
        box-shadow: var(--shadow);
        transition: transform 0.18s ease, border-color 0.18s ease;
        height: 100%;
    }}
    .kpi-card:hover {{
        transform: translateY(-2px);
        border-color: var(--border-strong);
    }}
    .kpi-top {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 0.6rem;
    }}
    .kpi-label {{
        font-size: 0.79rem;
        font-weight: 600;
        color: var(--text-muted) !important;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }}
    .kpi-icon-pill {{
        width: 30px;
        height: 30px;
        border-radius: 8px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 0.92rem;
        font-weight: 700;
    }}
    .kpi-value {{
        font-size: 1.65rem;
        font-weight: 800;
        color: var(--text) !important;
        font-variant-numeric: tabular-nums;
        letter-spacing: -0.02em;
        line-height: 1.2;
        margin-bottom: 0.35rem;
    }}
    .kpi-sub {{
        font-size: 0.78rem;
        color: var(--text-muted) !important;
        font-weight: 500;
    }}

    /* Section Header */
    .section-card {{
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 14px;
        padding: 1.15rem 1.35rem;
        box-shadow: var(--shadow);
        margin-bottom: 1rem;
    }}
    .section-heading {{
        font-size: 1.05rem;
        font-weight: 700;
        color: var(--text) !important;
        margin: 0 0 0.25rem 0;
    }}
    .section-sub {{
        font-size: 0.82rem;
        color: var(--text-muted) !important;
        margin: 0 0 0.75rem 0;
    }}

    /* Insight Pills */
    .insight-item {{
        display: flex;
        align-items: flex-start;
        gap: 0.7rem;
        background: var(--surface);
        border: 1px solid var(--border);
        border-left: 3px solid var(--primary);
        border-radius: 10px;
        padding: 0.75rem 0.95rem;
        margin-bottom: 0.55rem;
    }}
    .insight-item.positive {{ border-left-color: var(--income); }}
    .insight-item.warning {{ border-left-color: var(--amber); }}
    .insight-item.negative {{ border-left-color: var(--expense); }}
    .insight-item.info {{ border-left-color: var(--primary); }}
    .insight-title {{
        font-size: 0.86rem;
        font-weight: 700;
        color: var(--text) !important;
        margin-bottom: 0.12rem;
    }}
    .insight-detail {{
        font-size: 0.8rem;
        color: var(--text-muted) !important;
        line-height: 1.4;
    }}

    /* Formula callout */
    .formula-box {{
        background: var(--surface-alt);
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 0.85rem 1.1rem;
        margin: 0.5rem 0 0.9rem 0;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.85rem;
        color: var(--text) !important;
    }}

    /* Streamlit native widget polish */
    div[data-testid="stMetric"] {{
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 0.85rem 1rem;
        box-shadow: var(--shadow);
    }}
    div[data-testid="stMetricLabel"] p {{
        color: var(--text-muted) !important;
        font-weight: 600 !important;
    }}
    div[data-testid="stMetricValue"] {{
        color: var(--text) !important;
        font-variant-numeric: tabular-nums;
    }}
    .stButton > button, .stDownloadButton > button {{
        border-radius: 10px !important;
        font-weight: 600 !important;
        transition: all 0.18s ease !important;
    }}
    .stButton > button[kind="primary"] {{
        background: #1D4ED8 !important;
        border: none !important;
        color: #FFFFFF !important;
    }}
    .stTabs [data-baseweb="tab-list"] {{
        gap: 0.4rem;
        border-bottom: 1px solid var(--border);
    }}
    .stTabs [data-baseweb="tab"] {{
        border-radius: 8px 8px 0 0;
        padding: 0.5rem 0.95rem;
        font-weight: 600;
        color: var(--text-muted);
    }}
    .stTabs [aria-selected="true"] {{
        color: var(--primary) !important;
        border-bottom-color: var(--primary) !important;
    }}
    div[data-testid="stDataFrame"] {{
        border: 1px solid var(--border);
        border-radius: 12px;
        overflow: hidden;
    }}
    /* Hide Streamlit footer & deploy clutter */
    footer {{ visibility: hidden; }}
    #MainMenu {{ visibility: hidden; }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)
    return p


def render_hero(badge: str, title: str, description: str) -> None:
    st.markdown(
        f"""
        <div class="hero-card">
            <div class="hero-badge">{badge}</div>
            <div class="hero-title">{title}</div>
            <p class="hero-desc">{description}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(
    label: str,
    value: str,
    subtitle: str,
    icon: str,
    accent_bg: str,
    accent_fg: str,
) -> None:
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-top">
                <div class="kpi-label">{label}</div>
                <div class="kpi-icon-pill" style="background:{accent_bg}; color:{accent_fg};">{icon}</div>
            </div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-sub">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_insight_card(tone: str, title: str, detail: str) -> None:
    st.markdown(
        f"""
        <div class="insight-item {tone}">
            <div>
                <div class="insight-title">{title}</div>
                <div class="insight-detail">{detail}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def style_plotly(fig: go.Figure, palette: dict, height: int = 340, title: str = "") -> go.Figure:
    """Apply consistent fintech styling to any Plotly figure."""
    fig.update_layout(
        template=palette["plotly_template"],
        height=height,
        title=dict(text=title, font=dict(size=14, color=palette["text"], family="Inter")) if title else None,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color=palette["text"], size=12),
        margin=dict(l=16, r=16, t=42 if title else 18, b=16),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1.0,
            font=dict(size=11, color=palette["text_muted"]),
        ),
        hoverlabel=dict(
            bgcolor=palette["surface"],
            bordercolor=palette["border_strong"],
            font=dict(color=palette["text"], family="Inter"),
        ),
    )
    fig.update_xaxes(showgrid=False, linecolor=palette["border"], tickfont=dict(color=palette["text_muted"]))
    fig.update_yaxes(gridcolor=palette["grid"], linecolor="rgba(0,0,0,0)", tickfont=dict(color=palette["text_muted"]))
    return fig

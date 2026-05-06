from __future__ import annotations

import streamlit as st

COLORS = {
    "primary": "#b7c9d6",
    "section": "#e6cbb3",
    "neutral": "#d9d9d9",
    "border": "#c5c5c5",
    "background": "#f5f7fa",
    "card": "#ffffff",
    "text": "#1f2933",
    "muted": "#667085",
    "danger": "#b42318",
    "warning": "#b54708",
    "success": "#067647",
}


def inject_global_styles() -> None:
    st.markdown(
        f"""
        <style>
        .stApp {{
            background: {COLORS['background']};
            color: {COLORS['text']};
        }}
        section[data-testid="stSidebar"] {{
            background: #ffffff;
            border-right: 1px solid {COLORS['border']};
        }}
        section[data-testid="stSidebar"] [data-testid="stRadio"] label {{
            padding: 0.25rem 0;
        }}
        div[data-testid="stMetric"] {{
            background: #ffffff;
            border: 1px solid {COLORS['border']};
            border-radius: 8px;
            padding: 0.85rem 1rem;
        }}
        .soc-card {{
            background: #ffffff;
            border: 1px solid {COLORS['border']};
            border-radius: 8px;
            padding: 1rem;
            margin-bottom: 0.75rem;
        }}
        .soc-section-title {{
            background: {COLORS['section']};
            border: 1px solid {COLORS['border']};
            border-radius: 6px;
            padding: 0.45rem 0.7rem;
            font-weight: 700;
            margin: 0.5rem 0 0.75rem;
        }}
        .soc-muted {{
            color: {COLORS['muted']};
            font-size: 0.88rem;
        }}
        .timeline-item {{
            border-left: 3px solid {COLORS['primary']};
            padding: 0.15rem 0 0.7rem 0.85rem;
            margin-left: 0.3rem;
        }}
        .timeline-event {{
            font-weight: 700;
        }}
        .timeline-meta {{
            color: {COLORS['muted']};
            font-size: 0.82rem;
        }}
        div[data-testid="stDataFrame"] {{
            border: 1px solid {COLORS['border']};
            border-radius: 8px;
        }}
        .block-container {{
            padding-top: 1.6rem;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )

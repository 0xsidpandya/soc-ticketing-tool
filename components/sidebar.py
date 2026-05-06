from __future__ import annotations

import streamlit as st

PAGES = [
    ("Dashboard", "Dashboard", "Overview and SOC performance"),
    ("Open Incident", "Open Incident", "Create and notify"),
    ("Close Incident", "Close Incident", "Closure workflow"),
    ("Incident Tracker", "Incident Tracker", "Operational updates"),
    ("Incident Explorer", "Incident Explorer", "Search and export"),
    ("SLA Monitor", "SLA Monitor", "Breach and aging watch"),
    ("Follow-up Queue", "Follow-up Queue", "Pending responses"),
    ("Reports & Export", "Reports & Export", "Excel and CSV"),
    ("Settings", "Settings", "Migration and app setup"),
]


def render_sidebar() -> str:
    with st.sidebar:
        st.markdown("### SOC Lifecycle")
        st.caption("Lightweight incident management")
        labels = [label for label, _, _ in PAGES]
        selected = st.radio("Navigation", labels, label_visibility="collapsed")
        page = next(page for label, page, _ in PAGES if label == selected)
        description = next(desc for label, _, desc in PAGES if label == selected)
        st.markdown("---")
        st.caption(description)
        return page

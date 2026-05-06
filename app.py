from __future__ import annotations

import streamlit as st

import database as db
from components.sidebar import render_sidebar
from pages import (
    close_incident,
    dashboard,
    followup_queue,
    incident_explorer,
    incident_tracker,
    open_incident,
    reports_export,
    settings,
    sla_monitor,
)
from styles import inject_global_styles


PAGE_RENDERERS = {
    "Dashboard": dashboard.render,
    "Open Incident": open_incident.render,
    "Close Incident": close_incident.render,
    "Incident Tracker": incident_tracker.render,
    "Incident Explorer": incident_explorer.render,
    "SLA Monitor": sla_monitor.render,
    "Follow-up Queue": followup_queue.render,
    "Reports & Export": reports_export.render,
    "Settings": settings.render,
}


def main() -> None:
    st.set_page_config(page_title="SOC Incident Lifecycle", layout="wide")
    db.init_db()
    inject_global_styles()
    page = render_sidebar()
    PAGE_RENDERERS[page]()


if __name__ == "__main__":
    main()

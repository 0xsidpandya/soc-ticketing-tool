from __future__ import annotations

import math

import pandas as pd
import streamlit as st
from streamlit.components.v1 import html

import database as db
from components.filters import render_incident_filters
from components.tables import export_buttons, incident_table
from components.timeline import render_timeline
from email_templates import render_initial_email
from incident_logic import close_incident, record_followup, update_status
from utils import STATUSES


def render() -> None:
    st.title("Incident Explorer")
    st.caption("Search, filter, sort, paginate, export, and take quick action on incidents.")

    filters, search = render_incident_filters("explorer")
    df = db.fetch_incidents(filters=filters, search=search)

    sort_col = st.selectbox("Sort by", [c for c in ["updated_at", "alert_detected", "severity", "status", "aging_days"] if c in df.columns], index=0)
    ascending = st.toggle("Ascending", value=False)
    if sort_col and not df.empty:
        df = df.sort_values(sort_col, ascending=ascending)

    page_size = st.selectbox("Rows per page", [10, 25, 50, 100], index=1)
    total_pages = max(math.ceil(len(df) / page_size), 1)
    page = st.number_input("Page", min_value=1, max_value=total_pages, value=1)
    start = (int(page) - 1) * page_size
    paged = df.iloc[start : start + page_size]
    incident_table(paged, "explorer_table", height=420)
    st.caption(f"Showing {len(paged)} of {len(df)} incidents.")
    export_buttons(df, "incident_export")

    st.markdown("### Quick Actions")
    if df.empty:
        return
    incident_id = st.selectbox("Incident", df["incident_id"].tolist(), key="explorer_action_id")
    incident = db.get_incident(incident_id)
    if not incident:
        return

    action = st.selectbox("Action", ["View Incident", "Add Follow-up", "Update Status", "Close Incident", "Export Incident"])
    if action == "View Incident":
        st.json({k: v for k, v in incident.items() if k != "legacy_raw_html"}, expanded=False)
        render_timeline(incident_id)
    elif action == "Add Follow-up":
        analyst = st.text_input("Sent By", value=incident.get("last_updated_by") or "")
        comments = st.text_area("Follow-up Notes")
        if st.button("Send Follow-up", use_container_width=True):
            email_html = record_followup(incident_id, analyst or "SOC Analyst", comments)
            st.success("Follow-up recorded.")
            html(email_html, height=360, scrolling=True)
    elif action == "Update Status":
        status = st.selectbox("New Status", STATUSES)
        analyst = st.text_input("Updated By", value=incident.get("last_updated_by") or "")
        comments = st.text_area("Update Comments")
        if st.button("Update", use_container_width=True):
            update_status(incident_id, status, analyst or "SOC Analyst", comments)
            st.success("Incident updated.")
            st.rerun()
    elif action == "Close Incident":
        analyst = st.text_input("Closed By", value=incident.get("last_updated_by") or "")
        comments = st.text_area("Closure Comments")
        if st.button("Close", use_container_width=True):
            if not comments:
                st.error("Closure comments are required.")
            else:
                email_html = close_incident(incident_id, analyst or "SOC Analyst", comments)
                st.success("Incident closed.")
                html(email_html, height=420, scrolling=True)
    elif action == "Export Incident":
        single = pd.DataFrame([incident])
        export_buttons(single, incident_id)
        st.download_button(
            "Download Initial Email HTML",
            render_initial_email(incident),
            file_name=f"{incident_id}_initial_email.html",
            mime="text/html",
            use_container_width=True,
        )

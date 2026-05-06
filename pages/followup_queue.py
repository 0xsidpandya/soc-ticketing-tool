from __future__ import annotations

import streamlit as st
from streamlit.components.v1 import html

import database as db
from components.tables import incident_table
from incident_logic import record_followup, refresh_followup_flags


def render() -> None:
    st.title("Follow-up Queue")
    st.caption("Automatic overdue detection for incidents awaiting client response.")
    overdue = refresh_followup_flags()
    if overdue.empty:
        st.success("No overdue follow-ups right now.")
        return

    incident_table(overdue, "followup_queue", height=360)
    incident_id = st.selectbox("Incident", overdue["incident_id"].tolist())
    incident = db.get_incident(incident_id)
    if not incident:
        return
    with st.form("queue_followup_form"):
        analyst = st.text_input("Sent By", value=incident.get("last_updated_by") or "")
        comments = st.text_area("Follow-up Notes", height=120)
        submitted = st.form_submit_button("Send Follow-up", use_container_width=True)
    if submitted:
        email_html = record_followup(incident_id, analyst or "SOC Analyst", comments)
        st.success("Follow-up recorded and queue flag cleared.")
        st.download_button("Download Follow-up Email HTML", email_html, file_name=f"{incident_id}_followup.html", mime="text/html")
        html(email_html, height=360, scrolling=True)

from __future__ import annotations

import streamlit as st
from streamlit.components.v1 import html

import database as db
from incident_logic import close_incident


def render() -> None:
    st.title("Close Incident")
    st.caption("Load an incident, capture closure comments, calculate MTTResolve, and generate closure communication.")

    incidents = db.fetch_incidents()
    ids = incidents["incident_id"].tolist() if not incidents.empty else []
    incident_id = st.selectbox("Incident ID", ids, index=0 if ids else None, placeholder="Select incident") if ids else st.text_input("Incident ID")
    incident = db.get_incident(incident_id) if incident_id else None

    if not incident:
        st.info("Select or enter an incident ID to load details.")
        return

    d1, d2, d3, d4 = st.columns(4)
    d1.metric("Severity", incident.get("severity") or "-")
    d2.metric("Status", incident.get("status") or "-")
    d3.metric("SLA", incident.get("sla_status") or "-")
    d4.metric("MTTA", f"{incident.get('mtta_hours') or 0}h")
    st.markdown(f"**Alert:** {incident.get('alert_title') or '-'}")
    st.caption(f"Alert detected: {incident.get('alert_detected') or '-'}")

    with st.form("close_incident_form"):
        analyst = st.text_input("Closed By", value=incident.get("last_updated_by") or "")
        closure_comments = st.text_area("Closure Comments", height=160)
        submitted = st.form_submit_button("Close Incident", use_container_width=True)

    if submitted:
        if not closure_comments:
            st.error("Closure comments are required.")
            return
        email_html = close_incident(incident["incident_id"], analyst or "SOC Analyst", closure_comments)
        st.success(f"{incident['incident_id']} closed.")
        st.download_button("Download Closure Email HTML", email_html, file_name=f"{incident['incident_id']}_closure_email.html", mime="text/html")
        html(email_html, height=520, scrolling=True)

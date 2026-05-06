from __future__ import annotations

import streamlit as st
from streamlit.components.v1 import html

import database as db
from components.tables import incident_table
from components.timeline import render_timeline
from incident_logic import record_client_response, record_followup, update_status
from utils import STATUSES


def render() -> None:
    st.title("Incident Tracker")
    st.caption("Operational incident updates, response tracking, follow-ups, and communication timeline.")

    df = db.fetch_incidents()
    incident_table(df, "tracker_table", height=300)
    if df.empty:
        return

    incident_id = st.selectbox("Select Incident", df["incident_id"].tolist())
    incident = db.get_incident(incident_id)
    if not incident:
        return

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Status", incident.get("status") or "-")
    c2.metric("Assigned", incident.get("assigned_to") or "Unassigned")
    c3.metric("Follow-ups", incident.get("followup_count") or 0)
    c4.metric("Client Responded", "Yes" if int(incident.get("client_responded") or 0) else "No")

    tabs = st.tabs(["Update Status", "Client Response", "Send Follow-up", "Timeline"])
    with tabs[0]:
        with st.form("status_update_form"):
            status = st.selectbox("New Status", STATUSES, index=STATUSES.index(incident.get("status")) if incident.get("status") in STATUSES else 0)
            analyst = st.text_input("Updated By", value=incident.get("last_updated_by") or "")
            comments = st.text_area("Update Comments", height=100)
            if st.form_submit_button("Update Status", use_container_width=True):
                update_status(incident_id, status, analyst or "SOC Analyst", comments)
                st.success("Incident updated.")
                st.rerun()
    with tabs[1]:
        with st.form("client_response_form"):
            analyst = st.text_input("Recorded By", value=incident.get("last_updated_by") or "", key="response_analyst")
            comments = st.text_area("Response Comments", height=120)
            if st.form_submit_button("Record Client Response", use_container_width=True):
                if not comments:
                    st.error("Response comments are required.")
                else:
                    record_client_response(incident_id, analyst or "SOC Analyst", comments)
                    st.success("Client response recorded.")
                    st.rerun()
    with tabs[2]:
        with st.form("followup_form"):
            analyst = st.text_input("Sent By", value=incident.get("last_updated_by") or "", key="followup_analyst")
            comments = st.text_area("Follow-up Notes", height=120)
            if st.form_submit_button("Send Follow-up", use_container_width=True):
                email_html = record_followup(incident_id, analyst or "SOC Analyst", comments)
                st.success("Follow-up recorded.")
                st.download_button("Download Follow-up Email HTML", email_html, file_name=f"{incident_id}_followup.html", mime="text/html")
                html(email_html, height=360, scrolling=True)
    with tabs[3]:
        render_timeline(incident_id)

from __future__ import annotations

import streamlit as st
from streamlit.components.v1 import html

from incident_logic import create_incident
from utils import SEVERITIES, STATUSES


def render() -> None:
    st.title("Open Incident")
    st.caption("Create a new SOC incident and generate the initial notification email.")

    with st.form("open_incident_form", clear_on_submit=False):
        st.markdown('<div class="soc-section-title">Basic Alert Info</div>', unsafe_allow_html=True)
        c1, c2 = st.columns([1, 2])
        alert_id = c1.text_input("Alert ID", placeholder="Optional source alert ID")
        alert_title = c2.text_input("Alert Title", placeholder="SOC Monitoring | ELK Alert | ...")
        c3, c4, c5 = st.columns(3)
        severity = c3.selectbox("Severity", SEVERITIES, index=2)
        risk_score = c4.number_input("Risk Score", min_value=0.0, max_value=100.0, value=47.0, step=1.0)
        status = c5.selectbox("Status", STATUSES, index=0)
        raw_alert_time = st.text_input("Raw Alert Time", placeholder="May 4, 2026 @ 16:49:43.465")

        with st.expander("Network Details", expanded=True):
            n1, n2, n3, n4 = st.columns(4)
            alert_source = n1.text_input("Alert Source", placeholder="system.security")
            affected_asset = n2.text_input("Affected Asset / Hostname")
            source_ip = n3.text_input("Source IP")
            destination_ip = n4.text_input("Destination IP")

        with st.expander("MITRE Details", expanded=True):
            m1, m2 = st.columns(2)
            mitre_tactic = m1.text_input("MITRE Tactic")
            mitre_technique = m2.text_input("MITRE Technique")

        tabs = st.tabs(["Threat Intel", "Analysis", "Recommendations", "Tracking"])
        with tabs[0]:
            threat_intel = st.text_area("Threat Intel", height=100)
            previous_occurrence = st.text_area("Previous Occurrence", height=80)
        with tabs[1]:
            analysis = st.text_area("Analysis", height=120)
            activity_pattern = st.text_area("Activity Pattern Indicates", height=90)
        with tabs[2]:
            recommendations = st.text_area("Recommendations", height=120)
        with tabs[3]:
            t1, t2, t3 = st.columns(3)
            assigned_to = t1.text_input("Assigned To", placeholder="Analyst name")
            created_by = t2.text_input("Created By", placeholder="Analyst name")
            tags = t3.text_input("Tags", placeholder="bruteforce, windows")
            remarks = st.text_area("Internal Remarks", height=80)

        submitted = st.form_submit_button("Create Incident", use_container_width=True)

    if submitted:
        if not alert_title or not raw_alert_time:
            st.error("Alert Title and Raw Alert Time are required.")
            return
        incident_id, email_html = create_incident(
            {
                "alert_id": alert_id,
                "alert_title": alert_title,
                "severity": severity,
                "risk_score": risk_score,
                "status": status,
                "raw_alert_time": raw_alert_time,
                "alert_source": alert_source,
                "affected_asset": affected_asset,
                "source_ip": source_ip,
                "destination_ip": destination_ip,
                "mitre_tactic": mitre_tactic,
                "mitre_technique": mitre_technique,
                "assigned_to": assigned_to,
                "created_by": created_by,
                "tags": tags,
                "remarks": remarks or analysis,
                "analysis": analysis,
                "activity_pattern": activity_pattern,
                "previous_occurrence": previous_occurrence,
                "threat_intel": threat_intel,
                "recommendations": recommendations,
            }
        )
        st.success(f"Incident created: {incident_id}")
        st.download_button("Download Initial Email HTML", email_html, file_name=f"{incident_id}_initial_email.html", mime="text/html")
        html(email_html, height=720, scrolling=True)

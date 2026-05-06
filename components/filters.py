from __future__ import annotations

import streamlit as st

import database as db
from utils import SEVERITIES, SLA_STATUSES, STATUSES


def render_incident_filters(prefix: str = "filters") -> tuple[dict[str, object], str]:
    with st.expander("Filters", expanded=True):
        c1, c2, c3, c4 = st.columns(4)
        severity = c1.multiselect("Severity", SEVERITIES, key=f"{prefix}_severity")
        status = c2.multiselect("Status", STATUSES, key=f"{prefix}_status")
        analysts = c3.multiselect("Assigned Analyst", db.distinct_values("assigned_to"), key=f"{prefix}_analyst")
        sla_status = c4.multiselect("SLA Status", SLA_STATUSES, key=f"{prefix}_sla")
        c5, c6, c7, c8 = st.columns(4)
        host = c5.text_input("Host", key=f"{prefix}_host")
        alert_source = c6.text_input("Alert Source", key=f"{prefix}_source")
        tags = c7.text_input("Tags", key=f"{prefix}_tags")
        search = c8.text_input("Search", placeholder="ID, alert, IP, host, MITRE", key=f"{prefix}_search")
        d1, d2 = st.columns(2)
        date_from = d1.date_input("From Alert Date", value=None, key=f"{prefix}_date_from")
        date_to = d2.date_input("To Alert Date", value=None, key=f"{prefix}_date_to")

    filters: dict[str, object] = {}
    if severity:
        filters["severity"] = severity
    if status:
        filters["status"] = status
    if analysts:
        filters["assigned_to"] = analysts
    if sla_status:
        filters["sla_status"] = sla_status
    if host:
        filters["affected_asset"] = host
    if alert_source:
        filters["alert_source"] = alert_source
    if tags:
        filters["tags"] = tags
    if date_from:
        filters["date_from"] = date_from
    if date_to:
        filters["date_to"] = date_to
    return filters, search

from __future__ import annotations

import pandas as pd
import streamlit as st

import charts
import database as db
from incident_logic import refresh_followup_flags


def _count(df: pd.DataFrame, column: str, value: object) -> int:
    if df.empty or column not in df:
        return 0
    return int((df[column] == value).sum())


def _avg(df: pd.DataFrame, column: str) -> str:
    if df.empty or column not in df:
        return "-"
    value = pd.to_numeric(df[column], errors="coerce").dropna().mean()
    return "-" if pd.isna(value) else f"{value:.2f}h"


def _plot(fig, fallback: str) -> None:
    if fig is None:
        st.caption(fallback)
    else:
        st.plotly_chart(fig, use_container_width=True)


def render() -> None:
    refresh_followup_flags()
    df = db.fetch_incidents()
    st.title("SOC Dashboard")
    st.caption("Incident lifecycle, SLA, response, and workload overview.")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Open Incidents", _count(df, "status", "Open"))
    c2.metric("In Progress", _count(df, "status", "In Progress"))
    c3.metric("Awaiting Client", _count(df, "status", "Awaiting Client"))
    c4.metric("Closed Incidents", _count(df, "status", "Closed"))

    c5, c6, c7, c8 = st.columns(4)
    c5.metric("SLA Breaches", _count(df, "sla_status", "Breached"))
    c6.metric("Follow-up Required", int(pd.to_numeric(df.get("followup_required", 0), errors="coerce").fillna(0).sum()) if not df.empty else 0)
    c7.metric("Avg MTTA", _avg(df, "mtta_hours"))
    c8.metric("Avg MTTResolve", _avg(df, "mttresolve_hours"))

    left, right = st.columns(2)
    with left:
        _plot(charts.incidents_by(df, "severity", "Incidents by Severity"), "Plotly is not installed or no severity data is available.")
        _plot(charts.trend(df[df.get("sla_status", "") == "Breached"] if not df.empty else df, "alert_detected", None, "SLA Breach Trend"), "No SLA breach trend is available.")
        _plot(charts.analyst_workload(df), "No analyst workload data is available.")
    with right:
        _plot(charts.incidents_by(df, "status", "Incidents by Status"), "No status data is available.")
        _plot(charts.trend(df, "alert_detected", "mtta_hours", "MTTA Trend"), "No MTTA trend is available.")
        _plot(charts.trend(df, "response_received_time", "mttresponse_hours", "Response Trend"), "No response trend is available.")

from __future__ import annotations

import pandas as pd
import streamlit as st

import database as db
from components.tables import incident_table
from incident_logic import refresh_followup_flags


def render() -> None:
    st.title("SLA Monitor")
    st.caption("Track breached incidents, pending acknowledgements, and aging exposure.")
    refresh_followup_flags()
    df = db.fetch_incidents()
    if df.empty:
        st.info("No incidents available.")
        return

    breached = df[df["sla_status"] == "Breached"]
    pending = df[df["sla_status"] == "Pending"]
    open_df = df[~df["status"].isin(["Closed", "Resolved"])]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Breached", len(breached))
    c2.metric("Pending SLA", len(pending))
    c3.metric("Open Aging Avg", f"{pd.to_numeric(open_df['aging_days'], errors='coerce').mean():.1f}d" if not open_df.empty else "-")
    c4.metric("Critical/High Open", int(open_df["severity"].isin(["Critical", "High"]).sum()))

    st.markdown("### SLA Breaches")
    incident_table(breached, "sla_breaches", height=300)
    st.markdown("### Open Incident SLA View")
    incident_table(open_df, "sla_open", height=360)

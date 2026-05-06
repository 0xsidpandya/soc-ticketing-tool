from __future__ import annotations

import pandas as pd
import streamlit as st

import database as db
from components.filters import render_incident_filters
from components.tables import export_buttons, incident_table


def _timeline_report() -> pd.DataFrame:
    with db.get_connection() as conn:
        return pd.read_sql_query(
            """
            SELECT i.incident_id, i.alert_title, i.severity, i.status,
                   t.event_type, t.event_time, t.performed_by, t.details
            FROM communication_timeline t
            JOIN incidents i ON i.incident_id = t.incident_id
            ORDER BY t.id DESC
            """,
            conn,
        )


def render() -> None:
    st.title("Reports & Export")
    st.caption("Export filtered incidents, selected incidents, SLA reports, and timeline reports.")

    tab1, tab2, tab3 = st.tabs(["Filtered Incidents", "SLA Report", "Timeline Report"])
    with tab1:
        filters, search = render_incident_filters("reports")
        df = db.fetch_incidents(filters=filters, search=search)
        incident_table(df, "reports_incidents", height=360)
        export_buttons(df, "filtered_incidents")
    with tab2:
        df = db.fetch_incidents(filters={"sla_status": "Breached"})
        incident_table(df, "reports_sla", height=360)
        export_buttons(df, "sla_report")
    with tab3:
        timeline = _timeline_report()
        if timeline.empty:
            st.info("No timeline events available.")
        else:
            st.dataframe(timeline, use_container_width=True, hide_index=True, height=420)
            export_buttons(timeline, "timeline_report")

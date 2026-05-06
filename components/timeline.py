from __future__ import annotations

import streamlit as st

import database as db


def render_timeline(incident_id: str) -> None:
    timeline = db.fetch_timeline(incident_id)
    if timeline.empty:
        st.caption("No communication timeline entries yet.")
        return
    for _, event in timeline.iterrows():
        st.markdown(
            f"""
            <div class="timeline-item">
                <div class="timeline-event">{event['event_type']}</div>
                <div class="timeline-meta">{event['event_time']} | {event.get('performed_by') or 'SOC'}</div>
                <div>{event.get('details') or ''}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

from __future__ import annotations

from typing import Any

from metrics import format_dt
from utils import to_int


def build_timeline_events(row: dict[str, Any]) -> list[dict[str, Any]]:
    incident_id = row["incident_id"]
    actor = row.get("last_updated_by") or row.get("created_by") or "migration"
    events: list[dict[str, Any]] = []

    def add(event_type: str, event_time: Any, details: str) -> None:
        event_time = format_dt(event_time)
        if event_time:
            events.append(
                {
                    "incident_id": incident_id,
                    "event_type": event_type,
                    "event_time": event_time,
                    "performed_by": actor,
                    "details": details,
                }
            )

    add("Incident Created", row.get("alert_detected"), "Historical incident reconstructed from activity tracker.")
    add("Initial Email Sent", row.get("email_sent_time"), "Historical initial email timestamp imported.")
    if to_int(row.get("followup_count")) > 0:
        add("Follow-up Sent", row.get("last_followup_sent_time"), f"Historical follow-up count: {row.get('followup_count')}.")
    add("Client Response Received", row.get("response_received_time"), "Historical client response timestamp imported.")
    if row.get("status") == "Closed" or row.get("closure_date"):
        add("Incident Closed", row.get("closure_date"), row.get("closure_comments") or "Historical closure timestamp imported.")
    return events

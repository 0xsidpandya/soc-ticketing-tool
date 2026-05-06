from __future__ import annotations

from typing import Any

import pandas as pd

import database as db
from email_templates import render_closure_email, render_followup_email, render_initial_email
from metrics import (
    build_initial_metric_fields,
    calculate_mttresolve,
    calculate_mttresponse,
    coerce_datetime,
    format_dt,
    now_ist,
    rebuild_metrics,
)
from utils import append_note, normalize_severity, normalize_status, parse_tags, severity_to_priority, to_float, to_int

FOLLOWUP_INTERVAL_HOURS = 24
CLOSED_STATUSES = {"Resolved", "Closed"}


def create_incident(form: dict[str, Any]) -> tuple[str, str]:
    severity = normalize_severity(form.get("severity"))
    metric_fields = build_initial_metric_fields(form.get("raw_alert_time") or form.get("alert_time"), severity)
    incident = {
        **form,
        **metric_fields,
        "severity": severity,
        "risk_score": to_float(form.get("risk_score")),
        "priority": form.get("priority") or severity_to_priority(severity),
        "status": normalize_status(form.get("status") or "Open"),
        "tags": parse_tags(form.get("tags")),
        "followup_count": 0,
        "followup_required": 0,
        "client_responded": 0,
        "created_by": form.get("created_by") or "SOC Analyst",
        "last_updated_by": form.get("created_by") or "SOC Analyst",
        "created_at": format_dt(now_ist()),
        "updated_at": format_dt(now_ist()),
    }
    incident_id = db.insert_incident(incident)
    incident["incident_id"] = incident_id
    db.add_timeline_event(
        incident_id,
        "Incident Created",
        f"Incident created for alert {incident.get('alert_id') or incident.get('alert_title')}.",
        incident.get("created_by"),
        incident.get("created_at"),
    )
    db.add_timeline_event(
        incident_id,
        "Initial Email Sent",
        "Initial notification email generated and queued using legacy timing rules.",
        incident.get("created_by"),
        incident.get("email_sent_time"),
    )
    return incident_id, render_initial_email(incident)


def update_status(incident_id: str, status: str, analyst: str, comments: str = "") -> None:
    status = normalize_status(status)
    incident = db.get_incident(incident_id)
    if not incident:
        raise ValueError(f"Incident {incident_id} not found")
    db.update_incident(
        incident_id,
        {"status": status, "last_updated_by": analyst, "remarks": append_note(incident.get("remarks"), comments)},
    )
    db.add_timeline_event(incident_id, "Incident Updated", comments or f"Status changed to {status}.", analyst)


def record_followup(incident_id: str, analyst: str, comments: str = "") -> str:
    incident = db.get_incident(incident_id)
    if not incident:
        raise ValueError(f"Incident {incident_id} not found")
    followup_count = to_int(incident.get("followup_count")) + 1
    sent_time = format_dt(now_ist())
    updates = {
        "followup_count": followup_count,
        "last_followup_sent_time": sent_time,
        "followup_required": 0,
        "status": "Awaiting Client" if incident.get("status") not in CLOSED_STATUSES else incident.get("status"),
        "last_updated_by": analyst,
        "remarks": append_note(incident.get("remarks"), comments),
    }
    db.update_incident(incident_id, updates)
    updated = db.get_incident(incident_id) or incident
    db.add_timeline_event(incident_id, "Follow-up Sent", comments or f"Follow-up #{followup_count} sent.", analyst, sent_time)
    return render_followup_email(updated, comments)


def record_client_response(incident_id: str, analyst: str, response_comments: str, response_time: Any = None) -> None:
    incident = db.get_incident(incident_id)
    if not incident:
        raise ValueError(f"Incident {incident_id} not found")
    response_time = format_dt(response_time or now_ist())
    db.update_incident(
        incident_id,
        {
            "response_received_time": response_time,
            "mttresponse_hours": calculate_mttresponse(incident.get("alert_detected"), response_time),
            "client_responded": 1,
            "followup_required": 0,
            "status": "In Progress" if incident.get("status") == "Awaiting Client" else incident.get("status"),
            "response_comments": append_note(incident.get("response_comments"), response_comments),
            "remarks": append_note(incident.get("remarks"), response_comments),
            "last_updated_by": analyst,
        },
    )
    db.add_timeline_event(incident_id, "Client Response Received", response_comments, analyst, response_time)


def close_incident(incident_id: str, analyst: str, closure_comments: str, closure_time: Any = None) -> str:
    incident = db.get_incident(incident_id)
    if not incident:
        raise ValueError(f"Incident {incident_id} not found")
    closure_date = format_dt(closure_time or now_ist())
    mttresolve = calculate_mttresolve(incident.get("alert_detected"), closure_date)
    updates = {
        "closure_date": closure_date,
        "mttresolve_hours": mttresolve,
        "status": "Closed",
        "followup_required": 0,
        "closure_comments": append_note(incident.get("closure_comments"), closure_comments),
        "remarks": append_note(incident.get("remarks"), closure_comments),
        "last_updated_by": analyst,
    }
    db.update_incident(incident_id, updates)
    db.add_timeline_event(incident_id, "Incident Closed", closure_comments, analyst, closure_date)
    closed = db.get_incident(incident_id) or {**incident, **updates}
    return render_closure_email(closed, closure_comments)


def refresh_followup_flags() -> pd.DataFrame:
    incidents = db.fetch_incidents()
    if incidents.empty:
        return incidents
    overdue_ids: list[str] = []
    now = now_ist()
    for _, row in incidents.iterrows():
        status = normalize_status(row.get("status"))
        if status in CLOSED_STATUSES or int(row.get("client_responded") or 0) == 1:
            required = 0
        else:
            anchor = row.get("last_followup_sent_time") or row.get("email_sent_time") or row.get("alert_detected")
            anchor_dt = coerce_datetime(anchor)
            required = int(bool(anchor_dt and (now - anchor_dt).total_seconds() / 3600 >= FOLLOWUP_INTERVAL_HOURS))
        if required != int(row.get("followup_required") or 0):
            db.update_incident(row["incident_id"], {"followup_required": required})
        if required:
            overdue_ids.append(row["incident_id"])
    if not overdue_ids:
        return incidents.iloc[0:0]
    return db.fetch_incidents(filters={"followup_required": 1})


def rebuild_and_update_metrics(incident_id: str) -> None:
    incident = db.get_incident(incident_id)
    if incident:
        db.update_incident(incident_id, rebuild_metrics(incident))

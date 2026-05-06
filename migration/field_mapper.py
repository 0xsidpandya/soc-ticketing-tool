from __future__ import annotations

import re
from typing import Any

from migration.timestamp_cleaner import normalize_timestamp
from utils import (
    clean_text,
    normalize_incident_id,
    normalize_severity,
    normalize_status,
    parse_tags,
    severity_to_priority,
    to_float,
    to_int,
)

COLUMN_ALIASES = {
    "alertid": "incident_id",
    "incidentid": "incident_id",
    "alertdetected": "alert_time",
    "emailsenttime": "email_sent_time",
    "acknowledgetime": "acknowledge_time",
    "subject": "alert_title",
    "alerttitle": "alert_title",
    "assignedto": "assigned_to",
    "assigned_to": "assigned_to",
    "alertsource": "alert_source",
    "affectedasset": "affected_asset",
    "severity": "severity",
    "riskscore": "risk_score",
    "mitretactic": "mitre_tactic",
    "mitretechnique": "mitre_technique",
    "status": "status",
    "remarks": "remarks",
    "followupcount": "followup_count",
    "lastfollowuptime": "last_followup_sent_time",
    "lastfollowupist": "last_followup_sent_time",
    "responsereceivedon": "response_received_time",
    "closurealertdate": "closure_date",
    "closuresummary": "closure_comments",
    "incidentcategory": "tags",
    "rawhtml": "legacy_raw_html",
    "user": "created_by",
    "fromemail": "created_by",
}


def _key(column: Any) -> str:
    return re.sub(r"[^a-z0-9]", "", str(column).lower())


def map_legacy_row(row: dict[str, Any]) -> tuple[dict[str, Any], set[str], int]:
    mapped: dict[str, Any] = {
        "created_by": "migration",
        "last_updated_by": "migration",
        "status": "Open",
        "severity": "Medium",
        "priority": "P3",
        "followup_count": 0,
        "followup_required": 0,
        "client_responded": 0,
    }
    unmapped: set[str] = set()
    normalized_timestamps = 0

    for column, value in row.items():
        alias = COLUMN_ALIASES.get(_key(column))
        if not alias:
            unmapped.add(str(column))
            continue
        mapped[alias] = value

    incident_id = normalize_incident_id(mapped.get("incident_id"))
    mapped["incident_id"] = incident_id
    mapped["alert_id"] = incident_id or clean_text(mapped.get("alert_id"))
    mapped["alert_title"] = clean_text(mapped.get("alert_title"), "Historical SOC Alert")
    mapped["severity"] = normalize_severity(mapped.get("severity"))
    mapped["risk_score"] = to_float(mapped.get("risk_score"))
    mapped["status"] = normalize_status(mapped.get("status"))
    mapped["priority"] = severity_to_priority(mapped["severity"])
    mapped["assigned_to"] = clean_text(mapped.get("assigned_to"), "Unassigned")
    mapped["created_by"] = clean_text(mapped.get("created_by"), "migration")
    mapped["last_updated_by"] = "migration"
    mapped["tags"] = parse_tags(mapped.get("tags"))
    mapped["followup_count"] = to_int(mapped.get("followup_count"))
    mapped["remarks"] = clean_text(mapped.get("remarks"))
    mapped["closure_comments"] = clean_text(mapped.get("closure_comments"))
    mapped["legacy_raw_html"] = clean_text(mapped.get("legacy_raw_html"))

    alert_detected, ok = normalize_timestamp(row.get("AlertDetected") or mapped.get("alert_time"))
    normalized_timestamps += int(ok)
    mapped["alert_time"] = alert_detected
    mapped["alert_detected"] = alert_detected

    email_sent_raw = row.get("EmailSentTime") or row.get("AcknowledgeTime") or mapped.get("email_sent_time")
    email_sent, ok = normalize_timestamp(email_sent_raw)
    normalized_timestamps += int(ok)
    mapped["email_sent_time"] = email_sent
    mapped["acknowledge_time"] = email_sent

    for source_key, target_key in [
        ("ResponseReceivedOn", "response_received_time"),
        ("ClosureAlertDate", "closure_date"),
        ("LastFollowUpTime", "last_followup_sent_time"),
        ("LastFollowup (IST)", "last_followup_sent_time"),
    ]:
        if row.get(source_key) is not None:
            value, ok = normalize_timestamp(row.get(source_key))
            normalized_timestamps += int(ok)
            if value:
                mapped[target_key] = value

    mapped["client_responded"] = int(bool(mapped.get("response_received_time")))
    return mapped, unmapped, normalized_timestamps

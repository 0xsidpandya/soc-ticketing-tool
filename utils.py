from __future__ import annotations

import math
import re
from typing import Any

SEVERITIES = ["Critical", "High", "Medium", "Low"]
STATUSES = ["Open", "In Progress", "Awaiting Client", "Resolved", "Closed"]
PRIORITIES = ["P1", "P2", "P3", "P4"]
SLA_STATUSES = ["Within SLA", "Breached", "Pending"]


def clean_value(value: Any, default: Any = "") -> Any:
    if value is None:
        return default
    if isinstance(value, float) and math.isnan(value):
        return default
    text = str(value)
    if text.strip().lower() in {"", "nan", "none", "nat"}:
        return default
    return value


def clean_text(value: Any, default: str = "") -> str:
    value = clean_value(value, default)
    return str(value).strip() if value is not None else default


def normalize_severity(value: Any) -> str:
    text = clean_text(value, "Medium").lower()
    if text in {"critical", "crit", "p1", "sev1"}:
        return "Critical"
    if text in {"high", "p2", "sev2"}:
        return "High"
    if text in {"medium", "med", "p3", "sev3"}:
        return "Medium"
    if text in {"low", "informational", "info", "p4", "sev4"}:
        return "Low"
    return "Medium"


def severity_to_priority(severity: Any) -> str:
    severity = normalize_severity(severity)
    return {"Critical": "P1", "High": "P2", "Medium": "P3", "Low": "P4"}[severity]


def normalize_status(value: Any) -> str:
    text = clean_text(value, "Open").lower().replace("_", " ").replace("-", " ")
    if text in {"closed", "close", "done"}:
        return "Closed"
    if text in {"resolved", "resolve", "remediated"}:
        return "Resolved"
    if text in {"awaiting client", "waiting client", "pending client", "awaiting response", "pending response"}:
        return "Awaiting Client"
    if text in {"in progress", "wip", "working", "investigating", "under investigation"}:
        return "In Progress"
    if text in {"open", "new", "created"}:
        return "Open"
    return "Open"


def normalize_incident_id(value: Any) -> str:
    text = clean_text(value)
    if not text:
        return ""
    text = text.translate(str.maketrans({"‐": "-", "‑": "-", "‒": "-", "–": "-", "—": "-", "−": "-"}))
    match = re.search(r"PRJ\s*[- ]\s*(\d+)\s*[- ]\s*INC\s*[- ]\s*(\d+)", text, re.IGNORECASE)
    if match:
        return f"PRJ-{int(match.group(1)):03d}-INC-{int(match.group(2)):03d}"
    return re.sub(r"\s+", "", text).replace("--", "-").upper()


def parse_tags(value: Any) -> str:
    text = clean_text(value)
    if not text:
        return ""
    parts = [p.strip() for p in re.split(r"[,;|]", text) if p.strip()]
    return ", ".join(dict.fromkeys(parts))


def to_int(value: Any, default: int = 0) -> int:
    try:
        if clean_value(value, None) is None:
            return default
        return int(float(value))
    except (TypeError, ValueError):
        return default


def to_float(value: Any, default: float = 0.0) -> float:
    try:
        if clean_value(value, None) is None:
            return default
        return float(value)
    except (TypeError, ValueError):
        return default


def bool_to_int(value: Any) -> int:
    if isinstance(value, bool):
        return int(value)
    text = clean_text(value).lower()
    return int(text in {"1", "true", "yes", "y", "responded", "closed"})


def append_note(existing: Any, note: str) -> str:
    existing_text = clean_text(existing)
    note = clean_text(note)
    if not note:
        return existing_text
    if not existing_text:
        return note
    return f"{existing_text}\n\n{note}"

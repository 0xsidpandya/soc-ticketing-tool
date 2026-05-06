from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo

import pandas as pd

from utils import normalize_severity

IST = ZoneInfo("Asia/Kolkata")
TIMESTAMP_FORMAT = "%d %b %Y %H:%M"
RAW_ALERT_FORMATS = (
    "%b %d, %Y @ %H:%M:%S.%f",
    "%b %d, %Y @ %H:%M:%S",
    "%b %d, %Y %H:%M:%S.%f",
    "%b %d, %Y %H:%M:%S",
)
SLA_MINUTES = {"Critical": 30, "High": 60, "Medium": 120, "Low": 240}


def now_ist(add_minutes: int = 0) -> datetime:
    return datetime.now(IST) + timedelta(minutes=add_minutes)


def format_dt(value: Any) -> str:
    dt = coerce_datetime(value)
    return dt.strftime(TIMESTAMP_FORMAT) if dt else ""


def coerce_datetime(value: Any) -> datetime | None:
    if value is None:
        return None
    try:
        if pd.isna(value):
            return None
    except (TypeError, ValueError):
        pass
    if isinstance(value, pd.Timestamp):
        if pd.isna(value):
            return None
        value = value.to_pydatetime()
    if isinstance(value, datetime):
        dt = value
        return dt.astimezone(IST) if dt.tzinfo else dt.replace(tzinfo=IST)

    text = str(value).strip()
    if not text or text.lower() in {"nan", "nat", "none"}:
        return None
    text = text.replace("_x000D_", " ").replace("T", " ")
    for fmt in RAW_ALERT_FORMATS + (TIMESTAMP_FORMAT, "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
        try:
            return datetime.strptime(text, fmt).replace(tzinfo=IST)
        except ValueError:
            pass
    parsed = pd.to_datetime(text, errors="coerce")
    if pd.isna(parsed):
        return None
    dt = parsed.to_pydatetime()
    return dt.astimezone(IST) if dt.tzinfo else dt.replace(tzinfo=IST)


def parse_alert_time(raw_value: Any) -> str:
    return format_dt(raw_value)


def elapsed_hours(start: Any, end: Any) -> float | None:
    start_dt = coerce_datetime(start)
    end_dt = coerce_datetime(end)
    if not start_dt or not end_dt:
        return None
    return round(max((end_dt - start_dt).total_seconds(), 0) / 3600, 2)


def aging_days(alert_detected: Any, reference: Any = None) -> int:
    alert_dt = coerce_datetime(alert_detected)
    if not alert_dt:
        return 0
    reference_dt = coerce_datetime(reference) if reference else now_ist()
    return max((reference_dt.date() - alert_dt.date()).days, 0)


def calculate_mtta(alert_detected: Any, acknowledge_time: Any) -> float | None:
    return elapsed_hours(alert_detected, acknowledge_time)


def calculate_mttresponse(alert_detected: Any, response_received_time: Any) -> float | None:
    return elapsed_hours(alert_detected, response_received_time)


def calculate_mttresolve(alert_detected: Any, closure_date: Any) -> float | None:
    return elapsed_hours(alert_detected, closure_date)


def derive_sla_status(severity: Any, mtta_hours: float | None) -> str:
    if mtta_hours is None:
        return "Pending"
    severity = normalize_severity(severity)
    return "Breached" if (mtta_hours * 60) > SLA_MINUTES[severity] else "Within SLA"


def build_initial_metric_fields(raw_alert_time: Any, severity: Any) -> dict[str, Any]:
    alert_time = parse_alert_time(raw_alert_time)
    email_sent_time = format_dt(now_ist(add_minutes=10))
    acknowledge_time = email_sent_time
    mtta = calculate_mtta(alert_time, acknowledge_time)
    return {
        "alert_time": alert_time,
        "alert_detected": alert_time,
        "email_sent_time": email_sent_time,
        "acknowledge_time": acknowledge_time,
        "aging_days": aging_days(alert_time),
        "mtta_hours": mtta,
        "sla_status": derive_sla_status(severity, mtta),
    }


def rebuild_metrics(row: dict[str, Any]) -> dict[str, Any]:
    alert_time = format_dt(row.get("alert_time") or row.get("alert_detected"))
    email_sent_time = format_dt(row.get("email_sent_time") or row.get("acknowledge_time"))
    acknowledge_time = email_sent_time
    response_time = format_dt(row.get("response_received_time"))
    closure_date = format_dt(row.get("closure_date"))
    mtta = calculate_mtta(alert_time, acknowledge_time)
    return {
        "alert_time": alert_time,
        "alert_detected": alert_time,
        "email_sent_time": email_sent_time,
        "acknowledge_time": acknowledge_time,
        "response_received_time": response_time,
        "closure_date": closure_date,
        "aging_days": aging_days(alert_time),
        "mtta_hours": mtta,
        "mttresponse_hours": calculate_mttresponse(alert_time, response_time),
        "mttresolve_hours": calculate_mttresolve(alert_time, closure_date),
        "sla_status": derive_sla_status(row.get("severity"), mtta),
    }

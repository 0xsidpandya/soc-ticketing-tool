from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

import database as db
from metrics import format_dt, now_ist
from migration.duplicate_handler import is_duplicate_incident
from migration.field_mapper import map_legacy_row
from migration.metrics_rebuilder import rebuild_legacy_metrics
from migration.migration_report import MigrationReport
from migration.timeline_builder import build_timeline_events

DEFAULT_SHEET_NAME = "Email Activity Tracker"


def migrate_excel(path: str | Path, sheet_name: str = DEFAULT_SHEET_NAME) -> MigrationReport:
    db.init_db()
    report = MigrationReport()
    path = Path(path)
    if not path.exists():
        report.errors.append(f"Workbook not found: {path}")
        return report

    try:
        frame = pd.read_excel(path, sheet_name=sheet_name)
    except Exception as exc:
        report.errors.append(f"Unable to read sheet '{sheet_name}': {exc}")
        return report

    for index, row in frame.iterrows():
        try:
            mapped, unmapped, normalized = map_legacy_row(row.to_dict())
            report.unmapped_columns.update(unmapped)
            report.normalized_timestamps_count += normalized
            if not mapped.get("incident_id") or not mapped.get("alert_detected"):
                report.malformed_records += 1
                continue
            if is_duplicate_incident(mapped["incident_id"]):
                report.duplicates_skipped += 1
                continue
            mapped = rebuild_legacy_metrics(mapped)
            mapped.setdefault("created_at", mapped.get("alert_detected") or format_dt(now_ist()))
            mapped.setdefault("updated_at", format_dt(now_ist()))
            if mapped.get("sla_status") == "Breached":
                report.sla_breaches_identified += 1
            db.insert_incident(mapped, preserve_id=True)
            events = build_timeline_events(mapped)
            if events:
                db.insert_many_timeline(events)
            report.imported_records += 1
        except Exception as exc:
            report.malformed_records += 1
            report.errors.append(f"Row {index + 2}: {exc}")
    return report


def preview_workbook(path: str | Path, sheet_name: str = DEFAULT_SHEET_NAME, rows: int = 10) -> pd.DataFrame:
    return pd.read_excel(Path(path), sheet_name=sheet_name, nrows=rows)

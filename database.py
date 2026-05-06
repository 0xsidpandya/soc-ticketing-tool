from __future__ import annotations

import re
import sqlite3
from pathlib import Path
from typing import Any, Iterable

import pandas as pd

from metrics import format_dt, now_ist
from utils import normalize_incident_id

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "soc_incidents.db"
INCIDENT_PREFIX = "PRJ-007-INC"

INCIDENT_COLUMNS = [
    "incident_id",
    "alert_id",
    "alert_title",
    "severity",
    "risk_score",
    "alert_source",
    "affected_asset",
    "source_ip",
    "destination_ip",
    "mitre_tactic",
    "mitre_technique",
    "assigned_to",
    "created_by",
    "last_updated_by",
    "status",
    "priority",
    "tags",
    "alert_time",
    "alert_detected",
    "email_sent_time",
    "acknowledge_time",
    "response_received_time",
    "closure_date",
    "aging_days",
    "mtta_hours",
    "mttresponse_hours",
    "mttresolve_hours",
    "sla_status",
    "followup_count",
    "last_followup_sent_time",
    "followup_required",
    "client_responded",
    "remarks",
    "created_at",
    "updated_at",
    "response_comments",
    "closure_comments",
    "legacy_raw_html",
]


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    return conn


def init_db() -> None:
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS incidents (
                incident_id TEXT PRIMARY KEY,
                alert_id TEXT,
                alert_title TEXT,
                severity TEXT,
                risk_score REAL,
                alert_source TEXT,
                affected_asset TEXT,
                source_ip TEXT,
                destination_ip TEXT,
                mitre_tactic TEXT,
                mitre_technique TEXT,
                assigned_to TEXT,
                created_by TEXT,
                last_updated_by TEXT,
                status TEXT,
                priority TEXT,
                tags TEXT,
                alert_time TEXT,
                alert_detected TEXT,
                email_sent_time TEXT,
                acknowledge_time TEXT,
                response_received_time TEXT,
                closure_date TEXT,
                aging_days INTEGER DEFAULT 0,
                mtta_hours REAL,
                mttresponse_hours REAL,
                mttresolve_hours REAL,
                sla_status TEXT,
                followup_count INTEGER DEFAULT 0,
                last_followup_sent_time TEXT,
                followup_required INTEGER DEFAULT 0,
                client_responded INTEGER DEFAULT 0,
                remarks TEXT,
                created_at TEXT,
                updated_at TEXT,
                response_comments TEXT,
                closure_comments TEXT,
                legacy_raw_html TEXT
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS communication_timeline (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                incident_id TEXT NOT NULL,
                event_type TEXT NOT NULL,
                event_time TEXT NOT NULL,
                performed_by TEXT,
                details TEXT,
                FOREIGN KEY (incident_id) REFERENCES incidents (incident_id)
                    ON DELETE CASCADE
            )
            """
        )
        conn.execute("CREATE INDEX IF NOT EXISTS idx_incidents_status ON incidents(status)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_incidents_severity ON incidents(severity)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_incidents_sla ON incidents(sla_status)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_incidents_assigned ON incidents(assigned_to)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_timeline_incident ON communication_timeline(incident_id)")


def _latest_sequence(conn: sqlite3.Connection) -> int:
    rows = conn.execute("SELECT incident_id FROM incidents WHERE incident_id LIKE ?", (f"{INCIDENT_PREFIX}-%",)).fetchall()
    latest = 0
    for row in rows:
        match = re.search(r"INC-(\d+)$", normalize_incident_id(row["incident_id"]))
        if match:
            latest = max(latest, int(match.group(1)))
    return latest


def generate_next_incident_id(conn: sqlite3.Connection | None = None) -> str:
    owns_conn = conn is None
    conn = conn or get_connection()
    try:
        sequence = _latest_sequence(conn) + 1
        return f"{INCIDENT_PREFIX}-{sequence:03d}"
    finally:
        if owns_conn:
            conn.close()


def add_timeline_event(
    incident_id: str,
    event_type: str,
    details: str = "",
    performed_by: str = "",
    event_time: Any = None,
    conn: sqlite3.Connection | None = None,
) -> None:
    owns_conn = conn is None
    conn = conn or get_connection()
    try:
        conn.execute(
            """
            INSERT INTO communication_timeline
                (incident_id, event_type, event_time, performed_by, details)
            VALUES (?, ?, ?, ?, ?)
            """,
            (incident_id, event_type, format_dt(event_time or now_ist()), performed_by, details),
        )
        if owns_conn:
            conn.commit()
    finally:
        if owns_conn:
            conn.close()


def insert_incident(data: dict[str, Any], preserve_id: bool = False) -> str:
    init_db()
    with get_connection() as conn:
        conn.execute("BEGIN IMMEDIATE")
        incident_id = normalize_incident_id(data.get("incident_id")) if preserve_id else ""
        if not incident_id:
            incident_id = generate_next_incident_id(conn)
        now = format_dt(now_ist())
        data = {**data, "incident_id": incident_id}
        data.setdefault("created_at", now)
        data.setdefault("updated_at", now)
        row = {column: data.get(column, "") for column in INCIDENT_COLUMNS}
        placeholders = ", ".join("?" for _ in INCIDENT_COLUMNS)
        conn.execute(
            f"INSERT INTO incidents ({', '.join(INCIDENT_COLUMNS)}) VALUES ({placeholders})",
            [row[column] for column in INCIDENT_COLUMNS],
        )
        conn.commit()
        return incident_id


def incident_exists(incident_id: str) -> bool:
    incident_id = normalize_incident_id(incident_id)
    with get_connection() as conn:
        row = conn.execute("SELECT 1 FROM incidents WHERE incident_id = ?", (incident_id,)).fetchone()
        return row is not None


def get_incident(incident_id: str) -> dict[str, Any] | None:
    incident_id = normalize_incident_id(incident_id)
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM incidents WHERE incident_id = ?", (incident_id,)).fetchone()
        return dict(row) if row else None


def update_incident(incident_id: str, updates: dict[str, Any]) -> None:
    allowed = [column for column in updates if column in INCIDENT_COLUMNS and column != "incident_id"]
    if not allowed:
        return
    updates = {**updates, "updated_at": format_dt(now_ist())}
    if "updated_at" not in allowed:
        allowed.append("updated_at")
    set_clause = ", ".join(f"{column} = ?" for column in allowed)
    values = [updates[column] for column in allowed] + [normalize_incident_id(incident_id)]
    with get_connection() as conn:
        conn.execute(f"UPDATE incidents SET {set_clause} WHERE incident_id = ?", values)


def fetch_incidents(filters: dict[str, Any] | None = None, search: str = "") -> pd.DataFrame:
    filters = filters or {}
    where: list[str] = []
    params: list[Any] = []
    date_from = filters.get("date_from")
    date_to = filters.get("date_to")
    like_columns = {"affected_asset", "alert_source", "tags"}

    for column, value in filters.items():
        if value in (None, "", [], "All"):
            continue
        if isinstance(value, list):
            placeholders = ", ".join("?" for _ in value)
            where.append(f"{column} IN ({placeholders})")
            params.extend(value)
        elif column in {"date_from", "date_to"}:
            continue
        elif column in like_columns:
            where.append(f"{column} LIKE ?")
            params.append(f"%{value}%")
        else:
            where.append(f"{column} = ?")
            params.append(value)

    if search:
        like = f"%{search}%"
        where.append(
            """
            (
                incident_id LIKE ? OR alert_id LIKE ? OR alert_title LIKE ? OR
                source_ip LIKE ? OR destination_ip LIKE ? OR affected_asset LIKE ? OR
                mitre_tactic LIKE ? OR mitre_technique LIKE ? OR tags LIKE ?
            )
            """
        )
        params.extend([like] * 9)

    query = "SELECT * FROM incidents"
    if where:
        query += " WHERE " + " AND ".join(where)
    query += " ORDER BY updated_at DESC, incident_id DESC"
    with get_connection() as conn:
        frame = pd.read_sql_query(query, conn, params=params)
    if not frame.empty and (date_from or date_to):
        parsed = pd.to_datetime(frame["alert_detected"], errors="coerce")
        if date_from:
            frame = frame[parsed.dt.date >= date_from]
            parsed = pd.to_datetime(frame["alert_detected"], errors="coerce")
        if date_to:
            frame = frame[parsed.dt.date <= date_to]
    return frame


def fetch_timeline(incident_id: str) -> pd.DataFrame:
    with get_connection() as conn:
        return pd.read_sql_query(
            """
            SELECT event_type, event_time, performed_by, details
            FROM communication_timeline
            WHERE incident_id = ?
            ORDER BY id ASC
            """,
            conn,
            params=(normalize_incident_id(incident_id),),
        )


def distinct_values(column: str) -> list[str]:
    if column not in INCIDENT_COLUMNS:
        return []
    with get_connection() as conn:
        rows = conn.execute(
            f"SELECT DISTINCT {column} FROM incidents WHERE {column} IS NOT NULL AND {column} != '' ORDER BY {column}"
        ).fetchall()
        return [row[0] for row in rows]


def insert_many_timeline(events: Iterable[dict[str, Any]], conn: sqlite3.Connection | None = None) -> None:
    owns_conn = conn is None
    conn = conn or get_connection()
    try:
        conn.executemany(
            """
            INSERT INTO communication_timeline
                (incident_id, event_type, event_time, performed_by, details)
            VALUES (:incident_id, :event_type, :event_time, :performed_by, :details)
            """,
            list(events),
        )
        if owns_conn:
            conn.commit()
    finally:
        if owns_conn:
            conn.close()

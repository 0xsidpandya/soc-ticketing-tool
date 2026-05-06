from __future__ import annotations

import database as db
from utils import normalize_incident_id


def is_duplicate_incident(incident_id: str) -> bool:
    normalized = normalize_incident_id(incident_id)
    return bool(normalized and db.incident_exists(normalized))

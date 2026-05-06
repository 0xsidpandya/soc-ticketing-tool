from __future__ import annotations

from typing import Any

from metrics import format_dt


def normalize_timestamp(value: Any) -> tuple[str, bool]:
    normalized = format_dt(value)
    return normalized, bool(normalized)

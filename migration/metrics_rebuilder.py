from __future__ import annotations

from typing import Any

from metrics import rebuild_metrics


def rebuild_legacy_metrics(row: dict[str, Any]) -> dict[str, Any]:
    metrics = rebuild_metrics(row)
    row.update(metrics)
    return row

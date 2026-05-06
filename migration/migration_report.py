from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class MigrationReport:
    imported_records: int = 0
    duplicates_skipped: int = 0
    malformed_records: int = 0
    sla_breaches_identified: int = 0
    normalized_timestamps_count: int = 0
    unmapped_columns: set[str] = field(default_factory=set)
    errors: list[str] = field(default_factory=list)

    def as_dict(self) -> dict[str, object]:
        return {
            "imported_records": self.imported_records,
            "duplicates_skipped": self.duplicates_skipped,
            "malformed_records": self.malformed_records,
            "unmapped_columns": sorted(self.unmapped_columns),
            "sla_breaches_identified": self.sla_breaches_identified,
            "normalized_timestamps_count": self.normalized_timestamps_count,
            "errors": self.errors,
        }

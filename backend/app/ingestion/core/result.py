"""Structured ingestion outcomes, validation issues, and reconciliation report."""

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from enum import Enum
import json
from pathlib import Path
from typing import Any


class ValidationOutcome(str, Enum):
    PASS = "PASS"
    PASS_WITH_WARNINGS = "PASS_WITH_WARNINGS"
    QUARANTINED = "QUARANTINED"
    REJECTED = "REJECTED"


@dataclass
class RecordIssue:
    rule_id: str
    outcome: ValidationOutcome
    record_identifier: str | None
    message: str


@dataclass
class IngestionReport:
    pipeline_name: str
    dataset_code: str
    contract_id: str
    input_path: str
    file_checksum: str
    dry_run: bool
    started_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    completed_at: str | None = None
    status: str = "running"
    run_id: str | None = None
    records_read: int = 0
    records_normalized: int = 0
    records_passed: int = 0
    records_with_warnings: int = 0
    records_quarantined: int = 0
    records_rejected: int = 0
    records_collapsed_duplicates: int = 0
    records_inserted: int = 0
    records_updated: int = 0
    records_skipped: int = 0
    final_db_count: int | None = None
    error_summary: str | None = None
    issues: list[RecordIssue] = field(default_factory=list)

    def add_issue(self, rule_id: str, outcome: ValidationOutcome, record_id: str | None, msg: str) -> None:
        self.issues.append(RecordIssue(rule_id=rule_id, outcome=outcome, record_identifier=record_id, message=msg))

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["issues"] = [
            {
                "rule_id": i.rule_id,
                "outcome": i.outcome.value,
                "record_identifier": i.record_identifier,
                "message": i.message,
            }
            for i in self.issues[:200]
        ]
        d["total_issues_logged"] = len(self.issues)
        return d

    def write_json(self, output_dir: Path) -> Path:
        output_dir.mkdir(parents=True, exist_ok=True)
        ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        out_path = output_dir / f"{self.pipeline_name}_{self.dataset_code}_{ts}.json"
        out_path.write_text(json.dumps(self.to_dict(), indent=2), encoding="utf-8")
        return out_path

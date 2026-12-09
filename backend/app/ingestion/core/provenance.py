"""Source registry synchronization, checksums, and ingestion run provenance tracking."""

import csv
from datetime import datetime, timezone
import hashlib
from pathlib import Path
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ingestion.core.result import IngestionReport, ValidationOutcome
from app.models.core import DataIngestionRun, DataQualityCheck, DataSource, SourceDataset

REPO_ROOT = Path(__file__).resolve().parents[4]
DEFAULT_REGISTRY_CSV = REPO_ROOT / "data_contracts" / "source_registry.csv"
PIPELINE_VERSION = "1.0.0"


def sha256_file(path: Path) -> str:
    """Compute SHA-256 checksum of a file or directory of files."""
    h = hashlib.sha256()
    if path.is_dir():
        for p in sorted(path.rglob("*")):
            if p.is_file():
                h.update(p.name.encode("utf-8"))
                h.update(p.read_bytes())
        return h.hexdigest()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _slug_source(name: str) -> str:
    return name.lower().replace(" ", "_").replace("/", "_").replace(".", "_").replace("&", "and")


def sync_source_registry(session: Session, registry_csv: Path = DEFAULT_REGISTRY_CSV) -> dict[str, SourceDataset]:
    """Idempotently seed/update data_sources and source_datasets from source_registry.csv."""
    if not registry_csv.exists():
        raise FileNotFoundError(f"Source registry CSV not found: {registry_csv}")

    datasets_by_code: dict[str, SourceDataset] = {}
    with registry_csv.open("r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            src_code = _slug_source(row["source_name"])
            src = session.execute(select(DataSource).where(DataSource.source_code == src_code)).scalar_one_or_none()
            if src is None:
                src = DataSource(
                    source_code=src_code,
                    name=row["source_name"],
                    organization=row["source_organization"],
                    source_category=row["source_category"],
                    official_url=row["original_url"] or None,
                    license_type=row["licensing_classification"] or None,
                    attribution_text=row["attribution_requirement"] or None,
                )
                session.add(src)
                session.flush()

            ds_code = row["source_dataset_id"]
            ds = session.execute(
                select(SourceDataset).where(SourceDataset.dataset_code == ds_code)
            ).scalar_one_or_none()
            temporal_cov = f"{row['observation_start']} to {row['observation_end']}".strip()
            if ds is None:
                ds = SourceDataset(
                    source_id=src.id,
                    dataset_code=ds_code,
                    name=row["dataset_name"],
                    version="v1",
                    geographic_coverage="Ghaziabad NCR",
                    geographic_resolution=row["geographic_resolution"],
                    temporal_coverage=temporal_cov,
                    collection_method=row["transformation_history"],
                    description=row["known_limitations"],
                    source_url_or_path=row["original_url"] or None,
                    license_status=row["licensing_classification"] or "not_verified",
                    attribution_required=bool(row["attribution_requirement"]),
                    scoring_eligibility=row["scoring_eligibility"],
                    ml_eligibility=row["ml_eligibility"],
                    ml_eligibility_reason=row["known_limitations"],
                    ml_eligibility_reviewed_at=datetime.now(timezone.utc),
                    ml_eligibility_source="data_contracts/source_registry.csv",
                    publication_eligibility=row["publication_eligibility"],
                    eligibility_reason=row["known_limitations"],
                    eligibility_reviewed_at=datetime.now(timezone.utc),
                    eligibility_source="data_contracts/source_registry.csv",
                )
                session.add(ds)
                session.flush()
            datasets_by_code[ds_code] = ds
    return datasets_by_code


def start_ingestion_run(
    session: Session,
    dataset: SourceDataset,
    checksum: str,
    metadata: dict[str, Any] | None = None,
) -> DataIngestionRun:
    """Create a running DataIngestionRun record."""
    run = DataIngestionRun(
        dataset_id=dataset.id,
        status="running",
        pipeline_version=PIPELINE_VERSION,
        file_checksum=checksum,
        execution_metadata=metadata,
    )
    session.add(run)
    session.flush()
    return run


def complete_ingestion_run(session: Session, run: DataIngestionRun, report: IngestionReport) -> None:
    """Update DataIngestionRun with final counts and record DataQualityCheck entries."""
    run.completed_at = datetime.now(timezone.utc)
    run.status = report.status
    run.records_read = report.records_read
    run.records_inserted = report.records_inserted
    run.records_updated = report.records_updated
    run.records_rejected = report.records_rejected + report.records_quarantined
    run.error_summary = report.error_summary

    # Record summary quality check
    qc_status = "passed"
    if report.records_rejected > 0 or report.records_quarantined > 0:
        qc_status = "warning" if report.records_inserted + report.records_updated + report.records_skipped > 0 else "failed"
    elif report.records_with_warnings > 0:
        qc_status = "warning"

    session.add(
        DataQualityCheck(
            dataset_id=run.dataset_id,
            ingestion_run_id=run.id,
            check_name=f"{report.pipeline_name}_reconciliation",
            check_category="reconciliation",
            status=qc_status,
            details=(
                f"read={report.records_read}, passed={report.records_passed}, "
                f"warnings={report.records_with_warnings}, quarantined={report.records_quarantined}, "
                f"rejected={report.records_rejected}, inserted={report.records_inserted}, "
                f"updated={report.records_updated}, skipped={report.records_skipped}"
            ),
        )
    )

    for issue in report.issues[:100]:
        issue_status = "warning" if issue.outcome == ValidationOutcome.PASS_WITH_WARNINGS else "failed"
        session.add(
            DataQualityCheck(
                dataset_id=run.dataset_id,
                ingestion_run_id=run.id,
                check_name=issue.rule_id,
                check_category="validation",
                status=issue_status,
                details=issue.message,
                record_identifier=issue.record_identifier,
            )
        )
    session.flush()

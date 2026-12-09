"""Shared BasePipeline lifecycle: read -> normalize -> validate -> stage -> load -> reconcile."""

from abc import ABC, abstractmethod
from datetime import datetime, timezone
import logging
from pathlib import Path
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.orm import Session

from app.ingestion.core.provenance import (
    complete_ingestion_run,
    sha256_file,
    start_ingestion_run,
    sync_source_registry,
)
from app.ingestion.core.result import IngestionReport, ValidationOutcome
from app.models.core import SourceDataset

logger = logging.getLogger("app.ingestion")
REPO_ROOT = Path(__file__).resolve().parents[4]
DEFAULT_LOG_DIR = REPO_ROOT / "backend" / "logs" / "ingestion"


class BasePipeline(ABC):
    """Template method pipeline ensuring provenance, validation, staging, and idempotency."""

    pipeline_name: str = ""
    dataset_code: str = ""
    contract_id: str = ""
    model_class: type[Any]

    def __init__(self, session: Session, log_dir: Path = DEFAULT_LOG_DIR, batch_size: int = 2000):
        self.session = session
        self.log_dir = log_dir
        self.batch_size = batch_size

    @abstractmethod
    def read_raw(self, input_path: Path) -> list[dict[str, Any]]:
        """Read raw records from input_path."""

    @abstractmethod
    def normalize_and_validate(
        self,
        raw_records: list[dict[str, Any]],
        dataset: SourceDataset,
        run_id: Any,
        report: IngestionReport,
    ) -> list[dict[str, Any]]:
        """Map raw records to canonical dicts, validate, and return staged valid rows."""

    @abstractmethod
    def conflict_columns(self) -> list[str]:
        """Return natural/unique key columns for PostgreSQL ON CONFLICT idempotency."""

    def update_columns(self) -> list[str] | None:
        """Columns to update on conflict; None means DO NOTHING (immutable/append-only)."""
        return None

    def pre_load_hook(self, dataset: SourceDataset, report: IngestionReport) -> None:
        """Optional hook to ensure parent registry rows (e.g. aqi_stations) exist."""

    def deduplicate_staged(
        self, staged: list[dict[str, Any]], report: IngestionReport
    ) -> list[dict[str, Any]]:
        """Collapse exact batch duplicates on conflict_columns()."""
        cols = self.conflict_columns()
        seen = set()
        unique = []
        for row in staged:
            key = tuple(row[c] for c in cols)
            if key in seen:
                report.records_collapsed_duplicates += 1
                continue
            seen.add(key)
            unique.append(row)
        return unique

    def run(self, input_path: Path, dry_run: bool = False) -> IngestionReport:
        """Execute full pipeline with transaction safety and reconciliation."""
        checksum = sha256_file(input_path)
        report = IngestionReport(
            pipeline_name=self.pipeline_name,
            dataset_code=self.dataset_code,
            contract_id=self.contract_id,
            input_path=str(input_path),
            file_checksum=checksum,
            dry_run=dry_run,
        )

        registry = sync_source_registry(self.session)
        if self.dataset_code not in registry:
            raise KeyError(f"Dataset '{self.dataset_code}' missing from source_registry.csv")
        dataset = registry[self.dataset_code]

        run_rec = None if dry_run else start_ingestion_run(
            self.session, dataset, checksum, metadata={"input_path": str(input_path)}
        )
        if run_rec:
            report.run_id = str(run_rec.id)

        try:
            raw_records = self.read_raw(input_path)
            report.records_read = len(raw_records)

            if not dry_run:
                self.pre_load_hook(dataset, report)

            staged = self.normalize_and_validate(
                raw_records, dataset, run_rec.id if run_rec else None, report
            )
            staged = self.deduplicate_staged(staged, report)

            if not dry_run and staged:
                self._write_staged_batches(staged, report)
                report.final_db_count = self.session.execute(
                    select(func.count()).select_from(self.model_class)
                ).scalar_one()

            report.status = "succeeded"
            report.completed_at = datetime.now(timezone.utc).isoformat()
            if run_rec:
                complete_ingestion_run(self.session, run_rec, report)
            self.session.commit()
        except Exception as exc:
            self.session.rollback()
            report.status = "failed"
            report.error_summary = str(exc)
            report.completed_at = datetime.now(timezone.utc).isoformat()
            logger.exception("Pipeline %s failed: %s", self.pipeline_name, exc)
            if not dry_run:
                # Record failed run in a clean transaction
                failed_run = start_ingestion_run(
                    self.session, dataset, checksum, metadata={"input_path": str(input_path)}
                )
                complete_ingestion_run(self.session, failed_run, report)
                self.session.commit()
            raise
        finally:
            report.write_json(self.log_dir)

        return report

    def _write_staged_batches(self, staged: list[dict[str, Any]], report: IngestionReport) -> None:
        table = self.model_class.__table__
        conflict_cols = self.conflict_columns()
        upd_cols = self.update_columns()

        for i in range(0, len(staged), self.batch_size):
            batch = staged[i : i + self.batch_size]
            stmt = pg_insert(table).values(batch)
            if upd_cols:
                set_map = {col: stmt.excluded[col] for col in upd_cols}
                stmt = stmt.on_conflict_do_update(
                    index_elements=conflict_cols, set_=set_map
                ).returning(table.c.id)
                affected = len(self.session.execute(stmt).fetchall())
                report.records_updated += affected
            else:
                stmt = stmt.on_conflict_do_nothing(index_elements=conflict_cols).returning(table.c.id)
                inserted = len(self.session.execute(stmt).fetchall())
                report.records_inserted += inserted
                report.records_skipped += len(batch) - inserted

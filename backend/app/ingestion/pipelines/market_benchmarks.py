"""NHB RESIDEX (Ghaziabad) and RBI HPI (Delhi) market benchmark ingestion pipeline."""

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.ingestion.core.base import BasePipeline
from app.ingestion.core.result import IngestionReport, ValidationOutcome
from app.ingestion.normalizers.normalizers import clean_null, to_float
from app.ingestion.readers.readers import read_csv_records
from app.ingestion.validators.validators import validate_quarter
from app.models.core import SourceDataset
from app.models.indicators import MarketBenchmark


class MarketBenchmarksPipeline(BasePipeline):
    pipeline_name = "market_benchmarks"
    dataset_code = "nhb_residex_ghaziabad_v1"
    contract_id = "market_hpi_canonical_v1"
    model_class = MarketBenchmark

    def __init__(self, session, target_provider: str = "NHB", **kwargs):
        super().__init__(session, **kwargs)
        self.target_provider = target_provider.upper()
        self.dataset_code = (
            "nhb_residex_ghaziabad_v1" if self.target_provider == "NHB" else "rbi_hpi_delhi_v1"
        )

    def read_raw(self, input_path: Path) -> list[dict[str, Any]]:
        rows = read_csv_records(input_path)
        if self.target_provider == "NHB":
            return [r for r in rows if "NHB" in (r.get("index_name") or "") and r.get("geography") == "Ghaziabad"]
        return [r for r in rows if "RBI" in (r.get("index_name") or "") and r.get("geography") == "Delhi"]

    def conflict_columns(self) -> list[str]:
        return ["index_name", "geographic_area", "index_type", "observation_quarter", "source_dataset_id"]

    def normalize_and_validate(
        self,
        raw_records: list[dict[str, Any]],
        dataset: SourceDataset,
        run_id: Any,
        report: IngestionReport,
    ) -> list[dict[str, Any]]:
        staged: list[dict[str, Any]] = []
        collected = datetime(2026, 12, 6, tzinfo=timezone.utc)

        for idx, raw in enumerate(raw_records):
            report.records_normalized += 1
            idx_name = clean_null(raw.get("index_name"))
            geo = clean_null(raw.get("geography"))
            geo_res = (clean_null(raw.get("geographic_resolution")) or "").lower()
            idx_type = clean_null(raw.get("price_basis"))
            base_yr = clean_null(raw.get("base_year"))
            qtr = clean_null(raw.get("quarter"))
            val = to_float(raw.get("index_value"))

            q_err = validate_quarter(qtr)
            if q_err or not idx_name or not geo or geo_res != "city" or not idx_type or not base_yr:
                report.records_rejected += 1
                report.add_issue("HPI-01", ValidationOutcome.REJECTED, str(idx), q_err or "Invalid benchmark metadata")
                continue

            if val is None:
                report.records_with_warnings += 1
            else:
                report.records_passed += 1

            staged.append(
                {
                    "provider": self.target_provider,
                    "index_name": idx_name,
                    "geographic_area": geo,
                    "geographic_resolution": geo_res,
                    "index_type": idx_type,
                    "base_year": base_yr,
                    "observation_quarter": qtr,
                    "index_value": val,
                    "source_dataset_id": dataset.id,
                    "ingestion_run_id": run_id,
                    "original_record_id": f"{idx_name}|{geo}|{qtr}",
                    "collected_at": collected,
                    "methodology_notes": f"Source URL: {clean_null(raw.get('source_url'))}",
                }
            )
        return staged

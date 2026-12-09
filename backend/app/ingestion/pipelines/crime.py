"""Ghaziabad District & Metro City macro crime context ingestion pipeline."""

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.ingestion.core.base import BasePipeline
from app.ingestion.core.result import IngestionReport, ValidationOutcome
from app.ingestion.normalizers.normalizers import clean_null, to_int
from app.ingestion.readers.readers import read_csv_records
from app.ingestion.validators.validators import validate_non_negative
from app.models.core import SourceDataset
from app.models.indicators import CrimeObservation

_AREA_TYPE_MAP = {
    "district": "district",
    "city": "metro_city",
    "metro_city": "metro_city",
    "state": "state",
}


class CrimePipeline(BasePipeline):
    pipeline_name = "crime"
    dataset_code = "crime_ghaziabad_historical_v1"
    contract_id = "crime_canonical_v1"
    model_class = CrimeObservation

    def read_raw(self, input_path: Path) -> list[dict[str, Any]]:
        return read_csv_records(input_path)

    def conflict_columns(self) -> list[str]:
        return [
            "administrative_unit",
            "geographic_resolution",
            "crime_category",
            "reporting_year",
            "reporting_authority",
            "source_dataset_id",
        ]

    def normalize_and_validate(
        self,
        raw_records: list[dict[str, Any]],
        dataset: SourceDataset,
        run_id: Any,
        report: IngestionReport,
    ) -> list[dict[str, Any]]:
        staged: list[dict[str, Any]] = []
        collected = datetime(2026, 12, 2, tzinfo=timezone.utc)

        for idx, raw in enumerate(raw_records):
            report.records_normalized += 1
            year = to_int(raw.get("year"))
            auth = clean_null(raw.get("source"))
            area_type_raw = (clean_null(raw.get("area_type")) or "").lower()
            geo_res = _AREA_TYPE_MAP.get(area_type_raw)
            admin_unit = clean_null(raw.get("area_name"))
            cat = clean_null(raw.get("crime_head"))
            cases = to_int(raw.get("cases_registered"))
            report_name = clean_null(raw.get("report_name"))
            page = clean_null(raw.get("page_number"))

            if not year or not auth or not geo_res or not admin_unit or not cat:
                report.records_rejected += 1
                report.add_issue("CRM-01", ValidationOutcome.REJECTED, str(idx), "Missing required crime fields")
                continue

            cnt_err = validate_non_negative(cases, "cases_registered", allow_null=True)
            if cnt_err:
                report.records_rejected += 1
                report.add_issue("CRM-01", ValidationOutcome.REJECTED, f"{auth}|{year}|{cat}", cnt_err)
                continue

            report.records_passed += 1
            staged.append(
                {
                    "administrative_unit": admin_unit,
                    "geographic_resolution": geo_res,
                    "crime_category": cat,
                    "cases_count": cases,
                    "rate_per_100k": None,
                    "reporting_year": year,
                    "reporting_authority": auth,
                    "source_dataset_id": dataset.id,
                    "ingestion_run_id": run_id,
                    "original_record_id": f"{auth}|{year}|p{page}|{cat}"[:200],
                    "collected_at": collected,
                    "limitations": f"{report_name} (p.{page}) — Macro context only; never assign to localities.",
                }
            )
        return staged

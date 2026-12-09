"""OSM Healthcare facilities ingestion pipeline (preserves distinct categories)."""

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from geoalchemy2.elements import WKTElement

from app.ingestion.core.base import BasePipeline
from app.ingestion.core.result import IngestionReport, ValidationOutcome
from app.ingestion.normalizers.normalizers import clean_null, make_point_wkt, to_float, to_int
from app.ingestion.readers.readers import read_csv_records
from app.ingestion.validators.validators import validate_lat_lon, validate_non_negative
from app.models.core import SourceDataset
from app.models.indicators import HealthcareFacility

_VALID_HC_CATEGORIES = {
    "hospital",
    "clinic",
    "pharmacy",
    "doctors",
    "centre",
    "dentist",
    "diagnostic_laboratory",
    "other",
}


class HealthcarePipeline(BasePipeline):
    pipeline_name = "healthcare"
    dataset_code = "osm_healthcare_v1"
    contract_id = "healthcare_canonical_v1"
    model_class = HealthcareFacility

    def read_raw(self, input_path: Path) -> list[dict[str, Any]]:
        return read_csv_records(input_path)

    def conflict_columns(self) -> list[str]:
        return ["source_dataset_id", "original_record_id"]

    def normalize_and_validate(
        self,
        raw_records: list[dict[str, Any]],
        dataset: SourceDataset,
        run_id: Any,
        report: IngestionReport,
    ) -> list[dict[str, Any]]:
        staged: list[dict[str, Any]] = []
        collected = datetime(2026, 12, 3, tzinfo=timezone.utc)

        for idx, raw in enumerate(raw_records):
            report.records_normalized += 1
            fac_code = clean_null(raw.get("facility_id"))
            orig_id = clean_null(raw.get("source_id")) or fac_code
            cat = (clean_null(raw.get("facility_type")) or "other").lower()
            lat = to_float(raw.get("latitude"))
            lon = to_float(raw.get("longitude"))
            cap = to_int(raw.get("capacity"))

            if not fac_code or not orig_id:
                report.records_rejected += 1
                report.add_issue("GEN-01", ValidationOutcome.REJECTED, str(idx), "Missing facility_id/source_id")
                continue
            if cat not in _VALID_HC_CATEGORIES:
                report.records_quarantined += 1
                report.add_issue("FAC-01", ValidationOutcome.QUARANTINED, fac_code, f"Invalid category '{cat}'")
                continue
            geo_err = validate_lat_lon(lat, lon)
            if geo_err:
                report.records_rejected += 1
                report.add_issue("GEO-01", ValidationOutcome.REJECTED, fac_code, geo_err)
                continue
            cap_err = validate_non_negative(cap, "capacity", allow_null=True)
            if cap_err:
                report.records_rejected += 1
                report.add_issue("FAC-02", ValidationOutcome.REJECTED, fac_code, cap_err)
                continue

            name = clean_null(raw.get("facility_name"))
            if name is None or cap is None:
                report.records_with_warnings += 1
            else:
                report.records_passed += 1

            staged.append(
                {
                    "facility_code": fac_code,
                    "name": name,
                    "facility_category": cat,
                    "facility_subtype": clean_null(raw.get("facility_subtype")),
                    "ownership": clean_null(raw.get("ownership")),
                    "speciality": clean_null(raw.get("speciality")),
                    "capacity": cap,
                    "address": clean_null(raw.get("address")),
                    "latitude": lat,
                    "longitude": lon,
                    "geom": WKTElement(make_point_wkt(lon, lat), srid=4326),
                    "source_dataset_id": dataset.id,
                    "ingestion_run_id": run_id,
                    "original_record_id": orig_id,
                    "collected_at": collected,
                    "data_quality_status": clean_null(raw.get("verification_status")) or "verified",
                }
            )
        return staged

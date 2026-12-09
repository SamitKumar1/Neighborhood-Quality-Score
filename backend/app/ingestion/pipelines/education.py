"""OSM Education facilities ingestion pipeline."""

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from geoalchemy2.elements import WKTElement

from app.ingestion.core.base import BasePipeline
from app.ingestion.core.result import IngestionReport, ValidationOutcome
from app.ingestion.normalizers.normalizers import clean_null, make_point_wkt, to_float
from app.ingestion.readers.readers import read_csv_records
from app.ingestion.validators.validators import validate_lat_lon
from app.models.core import SourceDataset
from app.models.indicators import EducationFacility

_VALID_EDU_TYPES = {"school", "college", "kindergarten", "university"}


class EducationPipeline(BasePipeline):
    pipeline_name = "education"
    dataset_code = "osm_education_v1"
    contract_id = "education_canonical_v1"
    model_class = EducationFacility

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
            fac_type = (clean_null(raw.get("facility_type")) or "").lower()
            lat = to_float(raw.get("latitude"))
            lon = to_float(raw.get("longitude"))

            if not fac_code or not orig_id:
                report.records_rejected += 1
                report.add_issue("GEN-01", ValidationOutcome.REJECTED, str(idx), "Missing facility_id/source_id")
                continue
            if fac_type not in _VALID_EDU_TYPES:
                report.records_quarantined += 1
                report.add_issue("EDU-01", ValidationOutcome.QUARANTINED, fac_code, f"Unsupported facility_type '{fac_type}'")
                continue
            geo_err = validate_lat_lon(lat, lon)
            if geo_err:
                report.records_rejected += 1
                report.add_issue("GEO-01", ValidationOutcome.REJECTED, fac_code, geo_err)
                continue

            name = clean_null(raw.get("facility_name"))
            ownership = clean_null(raw.get("ownership"))
            level = clean_null(raw.get("education_level"))
            if name is None or ownership is None or level is None:
                report.records_with_warnings += 1
            else:
                report.records_passed += 1

            staged.append(
                {
                    "facility_code": fac_code,
                    "name": name,
                    "facility_type": fac_type,
                    "classification": clean_null(raw.get("school_category")),
                    "education_level": level,
                    "ownership": ownership,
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

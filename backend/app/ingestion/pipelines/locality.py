"""Canonical locality registry ingestion pipeline."""

from datetime import date
from pathlib import Path
from typing import Any

from geoalchemy2.elements import WKTElement

from app.ingestion.core.base import BasePipeline
from app.ingestion.core.result import IngestionReport, ValidationOutcome
from app.ingestion.normalizers.normalizers import clean_null, make_point_wkt, slugify, to_float
from app.ingestion.readers.readers import read_json_records
from app.ingestion.validators.validators import validate_lat_lon
from app.models.core import Locality, SourceDataset


class LocalityPipeline(BasePipeline):
    pipeline_name = "locality"
    dataset_code = "osm_validated_localities_v1"
    contract_id = "localities_canonical_v1"
    model_class = Locality

    def read_raw(self, input_path: Path) -> list[dict[str, Any]]:
        data = read_json_records(input_path)
        if not isinstance(data, list):
            raise ValueError("Expected list of locality objects in validated_localities.json")
        return data

    def conflict_columns(self) -> list[str]:
        return ["locality_code"]

    def update_columns(self) -> list[str]:
        return [
            "latitude",
            "longitude",
            "reference_point_geom",
            "coordinate_confidence",
            "coordinate_source",
            "limitations",
        ]

    def normalize_and_validate(
        self,
        raw_records: list[dict[str, Any]],
        dataset: SourceDataset,
        run_id: Any,
        report: IngestionReport,
    ) -> list[dict[str, Any]]:
        staged: list[dict[str, Any]] = []
        for idx, raw in enumerate(raw_records):
            report.records_normalized += 1
            name = clean_null(raw.get("locality"))
            lat = to_float(raw.get("latitude"))
            lon = to_float(raw.get("longitude"))
            conf = (clean_null(raw.get("coordinate_confidence")) or "unknown").lower()
            src = clean_null(raw.get("coordinate_source"))
            note = clean_null(raw.get("validation_note"))

            if not name or not src:
                report.records_rejected += 1
                report.add_issue("GEN-01", ValidationOutcome.REJECTED, str(idx), "Missing locality name or source")
                continue
            geo_err = validate_lat_lon(lat, lon)
            if geo_err:
                report.records_rejected += 1
                report.add_issue("GEO-01", ValidationOutcome.REJECTED, name, geo_err)
                continue

            if conf == "low":
                report.records_with_warnings += 1
                report.add_issue(
                    "LOC-01",
                    ValidationOutcome.PASS_WITH_WARNINGS,
                    name,
                    "Low-confidence proxy coordinate preserved (no boundary fabricated)",
                )
            else:
                report.records_passed += 1

            staged.append(
                {
                    "locality_code": slugify(name),
                    "name": name,
                    "city": "Ghaziabad",
                    "district": "Ghaziabad",
                    "state": "Uttar Pradesh",
                    "latitude": lat,
                    "longitude": lon,
                    "reference_point_geom": WKTElement(make_point_wkt(lon, lat), srid=4326),
                    "boundary_geom": None,
                    "reference_point_type": "proxy_point",
                    "coordinate_confidence": conf,
                    "coordinate_source": src,
                    "coordinate_verified_at": date(2026, 12, 6),
                    "boundary_availability_status": "unavailable",
                    "limitations": note,
                }
            )
        return staged

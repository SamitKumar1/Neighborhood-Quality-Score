"""OSM Parks and Green Spaces ingestion pipeline."""

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from geoalchemy2.elements import WKTElement
from shapely.geometry import LineString, Polygon

from app.ingestion.core.base import BasePipeline
from app.ingestion.core.result import IngestionReport, ValidationOutcome
from app.ingestion.normalizers.normalizers import clean_null, make_point_wkt
from app.ingestion.readers.readers import read_json_records
from app.ingestion.validators.validators import validate_wkt_geometry
from app.models.core import SourceDataset
from app.models.indicators import GreenSpace


class GreenSpacesPipeline(BasePipeline):
    pipeline_name = "green_spaces"
    dataset_code = "osm_green_spaces_v1"
    contract_id = "green_spaces_canonical_v1"
    model_class = GreenSpace

    def read_raw(self, input_path: Path) -> list[dict[str, Any]]:
        if input_path.is_dir():
            elements: list[dict[str, Any]] = []
            for fp in sorted(input_path.glob("green_*_3km.json")):
                data = read_json_records(fp)
                elements.extend(data.get("elements", []))
            return elements
        data = read_json_records(input_path)
        return list(data.get("elements", []))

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
        collected = datetime(2026, 12, 5, tzinfo=timezone.utc)

        for idx, el in enumerate(raw_records):
            report.records_normalized += 1
            el_type = el.get("type")
            el_id = el.get("id")
            if not el_type or el_id is None:
                report.records_rejected += 1
                report.add_issue("GEN-01", ValidationOutcome.REJECTED, str(idx), "Missing OSM type/id")
                continue

            orig_id = f"{el_type}/{el_id}"
            space_code = f"osm_{el_type}_{el_id}"
            tags = el.get("tags") or {}
            cat = clean_null(tags.get("leisure")) or clean_null(tags.get("landuse")) or clean_null(tags.get("natural"))
            if not cat:
                report.records_quarantined += 1
                report.add_issue("GRN-CAT", ValidationOutcome.QUARANTINED, orig_id, "Missing leisure/landuse/natural tag")
                continue

            wkt_str: str | None = None
            if el_type == "node" and el.get("lat") is not None and el.get("lon") is not None:
                wkt_str = make_point_wkt(float(el["lon"]), float(el["lat"]))
            elif "geometry" in el and isinstance(el["geometry"], list) and len(el["geometry"]) >= 2:
                coords = [(float(pt["lon"]), float(pt["lat"])) for pt in el["geometry"] if "lat" in pt and "lon" in pt]
                if len(coords) >= 4 and coords[0] == coords[-1]:
                    poly = Polygon(coords)
                    if not poly.is_valid:
                        poly = poly.buffer(0)
                    wkt_str = poly.wkt
                elif len(coords) >= 2:
                    wkt_str = LineString(coords).wkt
            elif isinstance(el.get("center"), dict):
                c = el["center"]
                wkt_str = make_point_wkt(float(c["lon"]), float(c["lat"]))

            geom_err = validate_wkt_geometry(wkt_str)
            if geom_err:
                report.records_quarantined += 1
                report.add_issue("GEO-02", ValidationOutcome.QUARANTINED, orig_id, geom_err)
                continue

            name = clean_null(tags.get("name"))
            if name is None:
                report.records_with_warnings += 1
            else:
                report.records_passed += 1

            staged.append(
                {
                    "space_code": space_code,
                    "name": name,
                    "green_space_category": cat,
                    "geom": WKTElement(wkt_str, srid=4326),
                    "area_sqm": None,
                    "source_dataset_id": dataset.id,
                    "ingestion_run_id": run_id,
                    "original_record_id": orig_id,
                    "collected_at": collected,
                    "attribution_text": "© OpenStreetMap contributors (ODbL)",
                }
            )
        return staged

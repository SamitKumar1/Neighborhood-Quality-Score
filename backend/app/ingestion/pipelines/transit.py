"""Operational transit stations and road corridors ingestion pipeline."""

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from geoalchemy2.elements import WKTElement

from app.ingestion.core.base import BasePipeline
from app.ingestion.core.result import IngestionReport, ValidationOutcome
from app.ingestion.normalizers.normalizers import (
    clean_null,
    geojson_geom_to_wkt,
    make_point_wkt,
    to_float,
)
from app.ingestion.readers.readers import read_csv_records, read_geojson_records
from app.ingestion.validators.validators import validate_lat_lon, validate_wkt_geometry
from app.models.core import SourceDataset
from app.models.indicators import TransitInfrastructure

_ROAD_TYPE_MAP = {
    "motorway": "expressway",
    "motorway_link": "expressway",
    "trunk": "elevated_road",
    "trunk_link": "elevated_road",
    "primary": "arterial_road",
    "primary_link": "arterial_road",
}


class TransitPipeline(BasePipeline):
    pipeline_name = "transit"
    dataset_code = "osm_transit_stations_v1"
    contract_id = "transit_canonical_v1"
    model_class = TransitInfrastructure

    def __init__(self, session, dataset_code: str = "osm_transit_stations_v1", **kwargs):
        super().__init__(session, **kwargs)
        self.dataset_code = dataset_code

    def read_raw(self, input_path: Path) -> list[dict[str, Any]]:
        if input_path.suffix.lower() == ".geojson":
            self.dataset_code = "osm_road_corridors_v1"
            return read_geojson_records(input_path)
        self.dataset_code = "osm_transit_stations_v1"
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
        verified_at = datetime(2026, 12, 6, tzinfo=timezone.utc)

        for idx, raw in enumerate(raw_records):
            report.records_normalized += 1
            if "geometry" in raw and "properties" in raw:
                props = raw["properties"] or {}
                orig_id = clean_null(props.get("osm_id"))
                name = clean_null(props.get("name")) or clean_null(props.get("ref")) or orig_id
                hw = (clean_null(props.get("highway")) or "").lower()
                infra_type = _ROAD_TYPE_MAP.get(hw, "arterial_road")
                try:
                    wkt_str = geojson_geom_to_wkt(raw["geometry"])
                except Exception as exc:
                    report.records_quarantined += 1
                    report.add_issue("GEO-02", ValidationOutcome.QUARANTINED, str(orig_id), str(exc))
                    continue
                network = None
                line_name = clean_null(props.get("ref"))
            else:
                orig_id = clean_null(raw.get("osm_id"))
                name = clean_null(raw.get("station_name"))
                mode = (clean_null(raw.get("mode")) or "").lower()
                infra_type = "rrts_station" if "rrts" in mode else "metro_station"
                lat = to_float(raw.get("latitude"))
                lon = to_float(raw.get("longitude"))
                geo_err = validate_lat_lon(lat, lon)
                if geo_err:
                    report.records_rejected += 1
                    report.add_issue("GEO-01", ValidationOutcome.REJECTED, str(orig_id), geo_err)
                    continue
                wkt_str = make_point_wkt(lon, lat)
                network = clean_null(raw.get("network"))
                line_name = clean_null(raw.get("line"))

            if not orig_id or not name:
                report.records_rejected += 1
                report.add_issue("GEN-01", ValidationOutcome.REJECTED, str(idx), "Missing osm_id or name")
                continue

            geom_err = validate_wkt_geometry(wkt_str)
            if geom_err:
                report.records_quarantined += 1
                report.add_issue("GEO-02", ValidationOutcome.QUARANTINED, orig_id, geom_err)
                continue

            report.records_passed += 1
            staged.append(
                {
                    "infra_code": orig_id,
                    "name": name,
                    "infra_type": infra_type,
                    "network": network,
                    "line_name": line_name,
                    "operational_status": "operational",
                    "geom": WKTElement(wkt_str, srid=4326),
                    "source_dataset_id": dataset.id,
                    "ingestion_run_id": run_id,
                    "original_record_id": orig_id,
                    "verified_at": verified_at,
                    "provenance_metadata": {"attribution": "© OpenStreetMap contributors (ODbL)"},
                }
            )
        return staged

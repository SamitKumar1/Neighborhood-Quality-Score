"""CPCB Historical 24H AQI stations and observations ingestion pipeline."""

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from geoalchemy2.elements import WKTElement
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert

from app.ingestion.core.base import BasePipeline, REPO_ROOT
from app.ingestion.core.result import IngestionReport, ValidationOutcome
from app.ingestion.normalizers.normalizers import (
    clean_null,
    make_point_wkt,
    parse_date,
    parse_timestamp,
    to_float,
)
from app.ingestion.readers.readers import read_csv_records
from app.ingestion.validators.validators import validate_non_negative
from app.models.core import SourceDataset
from app.models.indicators import AqiObservation, AqiStation

_DEFAULT_STATIONS_CSV = REPO_ROOT / "backend" / "research" / "aqi" / "processed" / "aqi_station_locality_distances.csv"

_POLLUTANT_COLUMNS = [
    ("PM2.5 (µg/m³)", "PM2.5", "µg/m³"),
    ("PM10 (µg/m³)", "PM10", "µg/m³"),
    ("NO2 (µg/m³)", "NO2", "µg/m³"),
    ("SO2 (µg/m³)", "SO2", "µg/m³"),
    ("NH3 (µg/m³)", "NH3", "µg/m³"),
    ("CO (mg/m³)", "CO", "mg/m³"),
    ("Ozone (µg/m³)", "O3", "µg/m³"),
]


class AqiHistorical24hPipeline(BasePipeline):
    pipeline_name = "aqi"
    dataset_code = "cpcb_historical_24h_v1"
    contract_id = "aqi_canonical_v1"
    model_class = AqiObservation

    def __init__(self, session, stations_csv: Path = _DEFAULT_STATIONS_CSV, **kwargs):
        super().__init__(session, **kwargs)
        self.stations_csv = stations_csv
        self._station_map: dict[str, Any] = {}

    def read_raw(self, input_path: Path) -> list[dict[str, Any]]:
        return read_csv_records(input_path)

    def conflict_columns(self) -> list[str]:
        return ["station_id", "pollutant_code", "observed_date", "averaging_period", "source_dataset_id"]

    def pre_load_hook(self, dataset: SourceDataset, report: IngestionReport) -> None:
        """Ensure all 9 CPCB monitoring stations exist in aqi_stations."""
        if self.stations_csv.exists():
            rows = read_csv_records(self.stations_csv)
            seen = {}
            for r in rows:
                sname = clean_null(r.get("station_name"))
                lat = to_float(r.get("station_latitude"))
                lon = to_float(r.get("station_longitude"))
                if sname and lat is not None and lon is not None:
                    code = sname.lower().replace(" ", "_").replace("-", "_")
                    seen[code] = {
                        "station_code": code,
                        "official_name": f"{sname}, Ghaziabad - UPPCB",
                        "location_name": sname,
                        "latitude": lat,
                        "longitude": lon,
                        "geom": WKTElement(make_point_wkt(lon, lat), srid=4326),
                        "monitoring_organization": "CPCB / UPPCB",
                        "source_dataset_id": dataset.id,
                    }
            if seen:
                stmt = pg_insert(AqiStation.__table__).values(list(seen.values())).on_conflict_do_nothing(
                    index_elements=["station_code"]
                )
                self.session.execute(stmt)
                self.session.flush()

        for stn in self.session.execute(select(AqiStation)).scalars().all():
            self._station_map[stn.station_code] = stn.id
            if stn.location_name:
                self._station_map[stn.location_name.lower()] = stn.id

    def normalize_and_validate(
        self,
        raw_records: list[dict[str, Any]],
        dataset: SourceDataset,
        run_id: Any,
        report: IngestionReport,
    ) -> list[dict[str, Any]]:
        # In dry_run, pre_load_hook wasn't run so populate _station_map from existing DB or stations_csv
        if not self._station_map:
            for stn in self.session.execute(select(AqiStation)).scalars().all():
                self._station_map[stn.station_code] = stn.id
            if not self._station_map and self.stations_csv.exists():
                for r in read_csv_records(self.stations_csv):
                    sname = clean_null(r.get("station_name"))
                    if sname:
                        self._station_map[sname.lower().replace(" ", "_").replace("-", "_")] = sname

        staged: list[dict[str, Any]] = []
        collected = datetime(2026, 12, 1, tzinfo=timezone.utc)

        for idx, raw in enumerate(raw_records):
            st_code = clean_null(raw.get("station_id"))
            st_name = clean_null(raw.get("station_name"))
            if st_code:
                st_code_norm = st_code.lower().replace(" ", "_").replace("-", "_")
            else:
                st_code_norm = ""

            station_id = self._station_map.get(st_code_norm) or (
                self._station_map.get(st_name.lower()) if st_name else None
            )
            if not station_id:
                report.records_quarantined += 1
                report.add_issue(
                    "AQI-STN",
                    ValidationOutcome.QUARANTINED,
                    f"{st_code}|{raw.get('date')}",
                    f"Unresolved station_id '{st_code}'",
                )
                continue

            try:
                obs_date = parse_date(raw.get("date"))
                obs_ts = parse_timestamp(raw.get("timestamp"))
            except ValueError as exc:
                report.records_rejected += 1
                report.add_issue("TMP-01", ValidationOutcome.REJECTED, str(idx), str(exc))
                continue

            if obs_date is None:
                report.records_rejected += 1
                report.add_issue("GEN-02", ValidationOutcome.REJECTED, str(idx), "Missing date")
                continue

            for col_name, pol_code, unit in _POLLUTANT_COLUMNS:
                report.records_normalized += 1
                val = to_float(raw.get(col_name))
                val_err = validate_non_negative(val, pol_code, allow_null=True)
                if val_err:
                    report.records_rejected += 1
                    report.add_issue("AQI-03", ValidationOutcome.REJECTED, f"{st_code}|{obs_date}|{pol_code}", val_err)
                    continue

                if val is None:
                    report.records_with_warnings += 1
                else:
                    report.records_passed += 1

                staged.append(
                    {
                        "station_id": station_id,
                        "pollutant_code": pol_code,
                        "value": val,
                        "unit": unit,
                        "averaging_period": "24H",
                        "observed_date": obs_date,
                        "observed_at": obs_ts,
                        "source_dataset_id": dataset.id,
                        "ingestion_run_id": run_id,
                        "original_record_id": f"{st_code}|{obs_date.isoformat()}|{pol_code}",
                        "collected_at": collected,
                        "validation_status": "verified" if pol_code in {"PM2.5", "PM10", "NO2", "SO2", "NH3"} else "excluded_from_8h_aqi",
                        "processing_metadata": {"source_file": clean_null(raw.get("source_file"))},
                    }
                )
        # Note: records_read in report reflects wide CSV rows; report unpivoted count in metadata/notes
        return staged

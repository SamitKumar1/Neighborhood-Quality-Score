"""Sentinel-2 satellite-derived NDVI green-cover observations ingestion pipeline."""

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from sqlalchemy import select

from app.ingestion.core.base import BasePipeline
from app.ingestion.core.result import IngestionReport, ValidationOutcome
from app.ingestion.normalizers.normalizers import clean_null, parse_date, to_float
from app.ingestion.readers.readers import read_csv_records
from app.models.core import Locality, SourceDataset
from app.models.indicators import GreenCoverObservation


class GreenCoverPipeline(BasePipeline):
    pipeline_name = "green_cover"
    dataset_code = "sentinel2_ndvi_v1"
    contract_id = "green_cover_canonical_v1"
    model_class = GreenCoverObservation

    def read_raw(self, input_path: Path) -> list[dict[str, Any]]:
        return read_csv_records(input_path)

    def conflict_columns(self) -> list[str]:
        return ["locality_id", "season_tag", "scene_id", "source_dataset_id"]

    def normalize_and_validate(
        self,
        raw_records: list[dict[str, Any]],
        dataset: SourceDataset,
        run_id: Any,
        report: IngestionReport,
    ) -> list[dict[str, Any]]:
        loc_map = {
            loc.name.lower(): loc.id for loc in self.session.execute(select(Locality)).scalars().all()
        }
        staged: list[dict[str, Any]] = []
        collected = datetime(2026, 12, 5, tzinfo=timezone.utc)

        for idx, raw in enumerate(raw_records):
            report.records_normalized += 1
            loc_name = clean_null(raw.get("locality"))
            loc_id = loc_map.get(loc_name.lower()) if loc_name else None
            if not loc_id:
                report.records_quarantined += 1
                report.add_issue("LOC-FK", ValidationOutcome.QUARANTINED, str(idx), f"Unknown locality '{loc_name}'")
                continue

            season_tag = clean_null(raw.get("season_tag"))
            scene_id = clean_null(raw.get("scene_id"))
            acq_date = parse_date(raw.get("acquisition_date"))
            buffer_km = to_float(raw.get("buffer_km"))
            mean_ndvi = to_float(raw.get("mean_ndvi"))
            median_ndvi = to_float(raw.get("median_ndvi"))
            veg_pct = to_float(raw.get("veg_pct_gt_0_20"))
            dense_pct = to_float(raw.get("dense_veg_pct_gt_0_30"))
            cloud_pct = to_float(raw.get("masked_cloud_pct"))

            if not season_tag or not scene_id or not acq_date or not buffer_km or buffer_km <= 0:
                report.records_rejected += 1
                report.add_issue("GRN-01", ValidationOutcome.REJECTED, f"{loc_name}|{scene_id}", "Invalid season/scene/date/buffer")
                continue
            if mean_ndvi is not None and not (-1.0 <= mean_ndvi <= 1.0):
                report.records_rejected += 1
                report.add_issue("GRN-01", ValidationOutcome.REJECTED, f"{loc_name}|{scene_id}", f"mean_ndvi {mean_ndvi} out of [-1, 1]")
                continue

            report.records_passed += 1
            staged.append(
                {
                    "locality_id": loc_id,
                    "observation_period": season_tag,
                    "season_tag": season_tag,
                    "acquisition_date": acq_date,
                    "buffer_km": buffer_km,
                    "mean_ndvi": mean_ndvi,
                    "median_ndvi": median_ndvi,
                    "veg_pct_gt_0_20": veg_pct,
                    "dense_veg_pct_gt_0_30": dense_pct,
                    "satellite_product": "Sentinel-2 L2A",
                    "scene_id": scene_id,
                    "resolution_m": 10.0,
                    "processing_baseline": clean_null(raw.get("processing_baseline")),
                    "cloud_pct": cloud_pct,
                    "raster_reference": f"backend/research/green_cover/data/raw/sentinel2/{loc_name.lower().replace(' ', '_')}_{season_tag}_{scene_id}.npy",
                    "source_dataset_id": dataset.id,
                    "ingestion_run_id": run_id,
                    "collected_at": collected,
                }
            )
        return staged

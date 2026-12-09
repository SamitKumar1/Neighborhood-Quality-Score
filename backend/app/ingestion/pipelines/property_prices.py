"""Locality quarterly property asking-price ingestion pipeline (99acres gated)."""

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from sqlalchemy import select

from app.ingestion.core.base import BasePipeline
from app.ingestion.core.result import IngestionReport, ValidationOutcome
from app.ingestion.normalizers.normalizers import clean_null, to_float
from app.ingestion.readers.readers import read_csv_records
from app.ingestion.validators.validators import validate_quarter
from app.models.core import Locality, SourceDataset
from app.models.indicators import PropertyPriceObservation


class PropertyPricesPipeline(BasePipeline):
    pipeline_name = "property_prices"
    dataset_code = "99acres_asking_prices_v1"
    contract_id = "property_prices_canonical_v1"
    model_class = PropertyPriceObservation

    def read_raw(self, input_path: Path) -> list[dict[str, Any]]:
        return read_csv_records(input_path)

    def conflict_columns(self) -> list[str]:
        return [
            "locality_id",
            "observation_quarter",
            "property_category",
            "area_basis",
            "price_type",
            "source_dataset_id",
        ]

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
        collected = datetime(2026, 12, 6, tzinfo=timezone.utc)

        for idx, raw in enumerate(raw_records):
            report.records_normalized += 1
            loc_name = clean_null(raw.get("locality"))
            loc_id = loc_map.get(loc_name.lower()) if loc_name else None
            if not loc_id:
                report.records_quarantined += 1
                report.add_issue("LOC-FK", ValidationOutcome.QUARANTINED, str(idx), f"Unknown locality '{loc_name}'")
                continue

            qtr = clean_null(raw.get("quarter"))
            q_err = validate_quarter(qtr)
            if q_err:
                report.records_rejected += 1
                report.add_issue("PRC-01", ValidationOutcome.REJECTED, f"{loc_name}|{qtr}", q_err)
                continue

            price = to_float(raw.get("average_price_per_sqft"))
            if price is not None and price <= 0:
                report.records_rejected += 1
                report.add_issue("PRC-01", ValidationOutcome.REJECTED, f"{loc_name}|{qtr}", f"Non-positive price {price}")
                continue

            prop_cat = clean_null(raw.get("property_type"))
            area_basis = clean_null(raw.get("area_basis"))
            price_type = clean_null(raw.get("price_type"))
            obs_period = clean_null(raw.get("observation_period"))

            if not prop_cat or not area_basis or price_type != "asking_price":
                report.records_rejected += 1
                report.add_issue("PRC-01", ValidationOutcome.REJECTED, f"{loc_name}|{qtr}", "Invalid property_type/area_basis/price_type")
                continue

            is_partial = bool(obs_period and "till" in obs_period.lower())
            if is_partial:
                report.records_with_warnings += 1
                report.add_issue("PRC-02", ValidationOutcome.PASS_WITH_WARNINGS, f"{loc_name}|{qtr}|{prop_cat}", f"Partial quarter: {obs_period}")
            else:
                report.records_passed += 1

            staged.append(
                {
                    "locality_id": loc_id,
                    "observation_quarter": qtr,
                    "observation_period": obs_period,
                    "is_partial_period": is_partial,
                    "price_per_sqft": price,
                    "property_category": prop_cat,
                    "area_basis": area_basis,
                    "price_type": price_type,
                    "source_dataset_id": dataset.id,
                    "ingestion_run_id": run_id,
                    "original_record_id": f"{loc_name}|{qtr}|{prop_cat}",
                    "collected_at": collected,
                    "data_quality_status": "partial" if is_partial else "conditional",
                    "publication_eligibility": "gated_pending_licensing",
                }
            )
        return staged

#!/usr/bin/env python3
"""Generate machine-readable & Markdown Phase 9 Evidence Inventory from PostgreSQL."""

from datetime import datetime, timezone
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from sqlalchemy import func, select
from app.database.connection import SessionLocal
from app.models.core import DataSource, Locality, SourceDataset
from app.models.indicators import (
    AqiObservation,
    AqiStation,
    CrimeObservation,
    EducationFacility,
    GreenCoverObservation,
    GreenSpace,
    HealthcareFacility,
    MarketBenchmark,
    PropertyPriceObservation,
    TransitInfrastructure,
)
from app.models.infrastructure import InfrastructureProject
from app.models.scoring import ScoreSnapshot
from app.services.publication_policy import PUBLIC_ELIGIBILITY_VALUES

ROOT = Path(__file__).resolve().parents[1]
OUT_JSON = ROOT / "docs" / "generated" / "phase9_evidence_inventory.json"
OUT_MD = ROOT / "docs" / "phase9_evidence_inventory.md"


def main() -> int:
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    warnings: list[str] = []

    with SessionLocal() as s:
        localities = [
            {
                "locality_code": l.locality_code,
                "name": l.name,
                "coordinate_confidence": l.coordinate_confidence,
                "reference_point_type": l.reference_point_type,
                "boundary_availability_status": l.boundary_availability_status,
            }
            for l in s.execute(select(Locality).order_by(Locality.name)).scalars()
        ]

        # Count observations per dataset_code where applicable
        table_counts_by_ds: dict[str, int] = {}
        for model in (
            AqiObservation,
            EducationFacility,
            HealthcareFacility,
            GreenCoverObservation,
            GreenSpace,
            TransitInfrastructure,
            CrimeObservation,
            InfrastructureProject,
            PropertyPriceObservation,
            MarketBenchmark,
        ):
            rows = s.execute(
                select(SourceDataset.dataset_code, func.count(model.id))
                .join(SourceDataset, model.source_dataset_id == SourceDataset.id)
                .group_by(SourceDataset.dataset_code)
            ).all()
            for code, cnt in rows:
                table_counts_by_ds[code] = table_counts_by_ds.get(code, 0) + int(cnt)

        # Station count
        aqi_station_count = int(s.execute(select(func.count(AqiStation.id))).scalar_one())
        snapshot_count = int(s.execute(select(func.count(ScoreSnapshot.id))).scalar_one())

        ds_rows = s.execute(
            select(SourceDataset, DataSource)
            .join(DataSource, SourceDataset.source_id == DataSource.id)
            .order_by(SourceDataset.dataset_code)
        ).all()

        public_datasets = []
        restricted_datasets = []
        for ds, src in ds_rows:
            is_public = ds.publication_eligibility in PUBLIC_ELIGIBILITY_VALUES
            if is_public and not ds.publication_eligibility:
                warnings.append(f"Public dataset {ds.dataset_code} lacks publication_eligibility.")
            if is_public and not (src.official_url or ds.source_url_or_path):
                warnings.append(f"Public dataset {ds.dataset_code} lacks source URL/reference.")

            entry = {
                "dataset_code": ds.dataset_code,
                "dataset_name": ds.name,
                "source_name": src.name,
                "organization": src.organization,
                "source_reference": ds.source_url_or_path or src.official_url,
                "publication_eligibility": ds.publication_eligibility,
                "classification": "public" if is_public else "internal_or_gated",
                "version": ds.version,
                "observation_period": ds.temporal_coverage,
                "geographic_coverage": ds.geographic_coverage,
                "geographic_resolution": ds.geographic_resolution,
                "record_count": table_counts_by_ds.get(ds.dataset_code, 0),
                "scoring_eligibility": ds.scoring_eligibility,
                "ml_eligibility": ds.ml_eligibility,
                "methodology_version": "v0.1-frozen",
            }
            if is_public:
                if ds.publication_eligibility not in PUBLIC_ELIGIBILITY_VALUES:
                    warnings.append(f"Internal dataset {ds.dataset_code} leaked into public inventory.")
                public_datasets.append(entry)
            else:
                restricted_datasets.append(entry)

    # Verify canonical 5 localities match
    expected_codes = {"vasundhara", "vaishali", "indirapuram", "pratap-vihar", "mohan-nagar"}
    actual_codes = {l["locality_code"] for l in localities}
    if actual_codes != expected_codes:
        warnings.append(f"Locality registry mismatch: {actual_codes} != {expected_codes}")

    inventory = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "methodology_version": "v0.1-frozen",
        "release_classification": "Internal Demonstration",
        "locality_count": len(localities),
        "localities": localities,
        "summary_counts": {
            "public_datasets": len(public_datasets),
            "restricted_datasets": len(restricted_datasets),
            "aqi_stations": aqi_station_count,
            "score_snapshots": snapshot_count,
        },
        "public_datasets": public_datasets,
        "restricted_datasets": restricted_datasets,
        "warnings": warnings,
    }
    OUT_JSON.write_text(json.dumps(inventory, indent=2) + "\n")

    lines = [
        "# Phase 9 — Auto-Generated Evidence Inventory",
        "",
        f"**Generated At:** `{inventory['generated_at']}`  ",
        f"**Methodology Version:** `{inventory['methodology_version']}`  ",
        f"**Localities:** `{len(localities)}` | **Public Datasets:** `{len(public_datasets)}` | **Restricted Datasets:** `{len(restricted_datasets)}` | **AQI Stations:** `{aqi_station_count}` | **Score Snapshots:** `{snapshot_count}`",
        "",
        "## Public Datasets (`publication_eligibility IN ('public', 'public_with_attribution')`)",
        "",
        "| Dataset Code | Organization | Period | Resolution | Records | Scoring Elig. |",
        "|---|---|---|---|---:|---|",
    ]
    for d in public_datasets:
        lines.append(
            f"| `{d['dataset_code']}` | {d['organization']} | `{d['observation_period']}` | `{d['geographic_resolution']}` | `{d['record_count']}` | `{d['scoring_eligibility']}` |"
        )
    lines.extend([
        "",
        "## Restricted / Internal Datasets (Excluded from Public Release)",
        "",
        "| Dataset Code | Organization | Eligibility | Records |",
        "|---|---|---|---:|",
    ])
    for d in restricted_datasets:
        lines.append(
            f"| `{d['dataset_code']}` | {d['organization']} | `{d['publication_eligibility']}` | `{d['record_count']}` |"
        )
    lines.extend(["", f"**Audit Warnings:** `{len(warnings)}`"])
    for w in warnings:
        lines.append(f"- WARNING: {w}")

    OUT_MD.write_text("\n".join(lines) + "\n")
    print(f"Wrote {OUT_JSON} and {OUT_MD} (warnings={len(warnings)})")
    return 1 if warnings else 0


if __name__ == "__main__":
    sys.exit(main())

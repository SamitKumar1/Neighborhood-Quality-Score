"""Populate the freshly migrated, disposable PostGIS database used by CI."""

from csv import DictReader
from datetime import date, datetime, timezone
from decimal import Decimal
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.database.connection import SessionLocal
from app.models.core import Locality, SourceDataset
from app.models.infrastructure import InfrastructureProject, ProjectLocalityImpact

INFRA_DATA = Path(__file__).resolve().parents[1] / "research/infrastructure/data"
# Collection date for both infrastructure sources in data_contracts/source_registry.csv.
VERIFIED_AT = datetime(2026, 12, 6, tzinfo=timezone.utc)


def optional_date(value: str) -> date | None:
    return None if value in ("", "Pending sanction") else date.fromisoformat(value)


def seed_infrastructure(session: Session) -> None:
    """Load the two CSVs outside the standard indicator ingestion pipelines."""
    sources = dict(session.execute(select(SourceDataset.dataset_code, SourceDataset.id)).all())
    localities = dict(session.execute(select(Locality.name, Locality.id)).all())
    projects = {}
    with (INFRA_DATA / "raw/official/projects_register.csv").open(encoding="utf-8-sig", newline="") as f:
        for row in DictReader(f):
            status = row["project_status"].lower()
            project = InfrastructureProject(
                project_code=row["project_id"],
                name=row["project_name"],
                infrastructure_type=row["project_type"],
                status="operational" if status == "completed" else status,
                announcement_date=optional_date(row["announcement_date"]),
                construction_start_date=optional_date(row["construction_start_date"]),
                expected_operational_date=optional_date(row["expected_completion_date"]),
                actual_operational_date=optional_date(row["actual_completion_date"]),
                description=row["notes"],
                source_dataset_id=sources["official_infra_register_v1"],
                source_url=row["source_url"],
                last_verified_at=VERIFIED_AT,
            )
            session.add(project)
            projects[project.project_code] = project
    session.flush()

    impacts = INFRA_DATA / "processed/project_locality_impact_sample.csv"
    with impacts.open(encoding="utf-8-sig", newline="") as f:
        for row in DictReader(f):
            distance = row["straight_line_km"]
            session.add(
                ProjectLocalityImpact(
                    project_id=projects[row["project_id"]].id,
                    locality_id=localities[row["locality"]],
                    distance_km=Decimal(distance) if distance else None,
                    distance_method="straight_line_reference_point" if distance else "other",
                    impact_type="connectivity",
                    impact_description=row["reference_feature"],
                    impact_confidence="unknown",
                    source_dataset_id=sources["infra_project_impact_sample_v1"],
                    verified_at=VERIFIED_AT,
                )
            )


if __name__ == "__main__":
    if get_settings().environment != "test":
        raise SystemExit("Infrastructure fixtures require APP_ENV=test")
    with SessionLocal.begin() as session:
        seed_infrastructure(session)

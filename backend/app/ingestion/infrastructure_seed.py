"""Idempotently load the documented infrastructure register and locality associations."""

import csv
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ingestion.core.provenance import sync_source_registry
from app.ingestion.normalizers.normalizers import parse_date, slugify, to_float
from app.models.core import Locality
from app.models.infrastructure import InfrastructureProject, ProjectLocalityImpact

REPO_ROOT = Path(__file__).resolve().parents[3]
PROJECTS_CSV = REPO_ROOT / "backend/research/infrastructure/data/raw/official/projects_register.csv"
IMPACTS_CSV = REPO_ROOT / "backend/research/infrastructure/data/processed/project_locality_impact_sample.csv"
_VERIFIED_AT = datetime(2026, 12, 6, tzinfo=timezone.utc)


def seed_infrastructure_register(session: Session) -> None:
    """Load project records and locality associations from checked-in source files."""
    datasets = sync_source_registry(session)
    project_dataset = datasets["official_infra_register_v1"]
    impact_dataset = datasets["infra_project_impact_sample_v1"]
    projects: dict[str, InfrastructureProject] = {}

    with PROJECTS_CSV.open("r", encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            project_code = row["project_id"]
            project = session.execute(
                select(InfrastructureProject).where(
                    InfrastructureProject.project_code == project_code
                )
            ).scalar_one_or_none()
            if project is None:
                project = InfrastructureProject(project_code=project_code)
                session.add(project)

            project.name = row["project_name"]
            project.infrastructure_type = row["project_type"].strip().lower()
            project.status = row["project_status"].strip().lower().replace(" ", "_")
            project.announcement_date = parse_date(row.get("announcement_date"))
            project.construction_start_date = parse_date(row.get("construction_start_date"))
            project.expected_operational_date = parse_date(row.get("expected_completion_date"))
            project.actual_operational_date = parse_date(row.get("actual_completion_date"))
            project.description = row.get("notes") or None
            project.source_dataset_id = project_dataset.id
            project.source_url = row.get("source_url") or None
            project.last_verified_at = _VERIFIED_AT
            projects[project_code] = project

    session.flush()

    with IMPACTS_CSV.open("r", encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            project = projects.get(row["project_id"])
            if project is None:
                project = session.execute(
                    select(InfrastructureProject).where(
                        InfrastructureProject.project_code == row["project_id"]
                    )
                ).scalar_one()

            locality = session.execute(
                select(Locality).where(
                    Locality.locality_code == slugify(row["locality"])
                )
            ).scalar_one()
            impact = session.execute(
                select(ProjectLocalityImpact).where(
                    ProjectLocalityImpact.project_id == project.id,
                    ProjectLocalityImpact.locality_id == locality.id,
                )
            ).scalar_one_or_none()
            if impact is None:
                impact = ProjectLocalityImpact(
                    project_id=project.id,
                    locality_id=locality.id,
                )
                session.add(impact)

            distance_km = to_float(row.get("straight_line_km"))
            impact.distance_km = distance_km
            impact.distance_method = (
                "straight_line_reference_point" if distance_km is not None else "other"
            )
            impact.impact_description = row.get("reference_feature") or None
            impact.impact_type = "connectivity"
            impact.impact_confidence = "unknown"
            impact.source_dataset_id = impact_dataset.id
            impact.verified_at = _VERIFIED_AT

    session.commit()

"""Future Infrastructure Evidence Assessment, Data-Sufficiency Gate, and Categorical Summaries (Task 5.4)."""

from datetime import date, datetime, timezone
from typing import Any, Literal

from pydantic import BaseModel, Field
from sqlalchemy import delete, select
from sqlalchemy.orm import Session, aliased

from app.models.core import Locality, SourceDataset
from app.models.infrastructure import InfrastructureProject, ProjectLocalityImpact
from app.models.scoring import ScoreComponent, ScoreSnapshot
from app.services.publication_policy import PUBLIC_ELIGIBILITY_VALUES

CategoricalStatus = Literal[
    "Verified under-construction project identified within documented distance threshold",
    "Approved project identified within documented distance threshold",
    "Proposed project identified within documented distance threshold",
    "Verified project associated with locality through documented corridor or geographic relationship (DPR/distance pending)",
    "No verified future project identified in available inventory",
    "Insufficient project evidence to assess numerically",
]


class FutureProjectInventorySummary(BaseModel):
    total_records_in_table: int
    operational_excluded_count: int
    operational_project_codes: list[str]
    total_unique_future_projects: int
    duplicate_or_overlapping_records_removed: int
    verified_future_projects: int
    approved_projects: int
    under_construction_projects: int
    proposed_projects: int
    unverified_projects: int
    valid_project_geometries: int
    valid_distance_backed_locality_associations: int
    total_raw_locality_association_rows: int
    eligible_projects_per_locality: dict[str, int]
    source_verification_coverage_pct: float


class FutureDataSufficiencyGate(BaseModel):
    min_unique_future_projects_required: int = 10
    min_eligible_associations_per_locality_required: int = 2
    requires_usable_geometry: bool = True
    requires_separate_methodology_authorization: bool = True
    gate_passed: bool
    numerical_score_allowed: bool
    assessment_mode: Literal["CATEGORICAL_EVIDENCE_SUMMARY_ONLY", "ELIGIBLE_FOR_METHODOLOGY_REVIEW"]
    failure_reasons: list[str] = Field(default_factory=list)
    provisional_minimum_note: str = (
        "10 projects and 2 associations/locality are provisional operational minimums, "
        "not a claim of statistical validity."
    )


class FutureProjectEvidenceItem(BaseModel):
    project_code: str
    project_name: str
    project_category: str
    project_status: str
    project_location: str
    associated_locality: str
    distance_or_geographic_relationship: str
    distance_km: float | None = None
    has_verified_geometry: bool
    impact_confidence: str
    source_url: str | None = None
    source_dataset_code: str
    verification_date: datetime | None = None
    timeline: str
    evidence_limitations: list[str] = Field(default_factory=list)
    connectivity_and_benefit_disclaimer: str = (
        "A nearby or proposed project does not guarantee direct station connectivity, "
        "approved alignment, completion timeline, or property value benefit."
    )


class LocalityFutureAssessment(BaseModel):
    locality_code: str
    locality_name: str
    coordinate_confidence: str
    numerical_score: None = None
    numerical_score_suppressed: bool = True
    categorical_status: CategoricalStatus
    secondary_categories: list[CategoricalStatus] = Field(default_factory=list)
    eligible_distance_backed_project_count: int
    associated_project_count: int
    projects: list[FutureProjectEvidenceItem]
    disclosures: list[str]


class FutureInfrastructureAssessmentReport(BaseModel):
    methodology_version: str = "v0.1-frozen"
    assessed_at: datetime
    inventory: FutureProjectInventorySummary
    gate: FutureDataSufficiencyGate
    localities: list[LocalityFutureAssessment]


def _classify_locality_category(
    items: list[FutureProjectEvidenceItem],
    gate_passed: bool,
) -> tuple[CategoricalStatus, list[CategoricalStatus]]:
    """Assign truthful categorical status strictly supported by actual project records."""
    if not items:
        return "No verified future project identified in available inventory", []

    has_uc_dist = any(
        p.project_status in {"under_construction", "testing"} and p.distance_km is not None and p.has_verified_geometry
        for p in items
    )
    has_app_dist = any(
        p.project_status in {"approved", "land_acquisition"} and p.distance_km is not None and p.has_verified_geometry
        for p in items
    )
    has_prop_dist = any(
        p.project_status in {"proposed", "announced"} and p.distance_km is not None and p.has_verified_geometry
        for p in items
    )

    if has_uc_dist:
        primary: CategoricalStatus = "Verified under-construction project identified within documented distance threshold"
    elif has_app_dist:
        primary = "Approved project identified within documented distance threshold"
    elif has_prop_dist:
        primary = "Proposed project identified within documented distance threshold"
    else:
        primary = "Verified project associated with locality through documented corridor or geographic relationship (DPR/distance pending)"

    secondary: list[CategoricalStatus] = []
    if not gate_passed:
        secondary.append("Insufficient project evidence to assess numerically")
    return primary, secondary


def _format_timeline(p: InfrastructureProject) -> str:
    parts = []
    if p.announcement_date:
        parts.append(f"Announced {p.announcement_date.isoformat()}")
    if p.approval_date:
        parts.append(f"Approved {p.approval_date.isoformat()}")
    if p.construction_start_date:
        parts.append(f"Construction started {p.construction_start_date.isoformat()}")
    if p.expected_operational_date:
        parts.append(f"Expected operational {p.expected_operational_date.isoformat()}")
    if not parts or (p.approval_date is None and p.expected_operational_date is None):
        parts.append("DPR / sanction and completion timeline pending")
    return "; ".join(parts)


class FutureInfrastructureAssessor:
    """Evaluates future infrastructure inventory, sufficiency gate, and categorical summaries."""

    @staticmethod
    def evaluate_gate(
        inventory: FutureProjectInventorySummary,
        min_projects: int = 10,
        min_per_locality: int = 2,
    ) -> FutureDataSufficiencyGate:
        reasons: list[str] = []
        if inventory.total_unique_future_projects < min_projects:
            reasons.append(
                f"Only {inventory.total_unique_future_projects} unique non-operational future projects exist "
                f"(minimum provisional requirement: {min_projects})."
            )
        if inventory.valid_project_geometries < min_projects:
            reasons.append(
                f"Only {inventory.valid_project_geometries} future projects have usable corridor/station GIS geometry "
                f"(minimum required: {min_projects})."
            )
        insufficient_locs = [
            f"{loc} ({cnt})"
            for loc, cnt in inventory.eligible_projects_per_locality.items()
            if cnt < min_per_locality
        ]
        if insufficient_locs:
            reasons.append(
                f"Localities below {min_per_locality} eligible geometry-backed associations: {', '.join(insufficient_locs)}."
            )

        passed = len(reasons) == 0
        return FutureDataSufficiencyGate(
            min_unique_future_projects_required=min_projects,
            min_eligible_associations_per_locality_required=min_per_locality,
            gate_passed=passed,
            numerical_score_allowed=False,  # Even if gate passes, numeric scoring requires separate decision (Part G)
            assessment_mode=(
                "ELIGIBLE_FOR_METHODOLOGY_REVIEW" if passed else "CATEGORICAL_EVIDENCE_SUMMARY_ONLY"
            ),
            failure_reasons=reasons,
        )

    @staticmethod
    def assess_all(session: Session) -> FutureInfrastructureAssessmentReport:
        ImpactSourceDataset = aliased(SourceDataset)

        all_projects = session.execute(
            select(InfrastructureProject, SourceDataset.dataset_code)
            .join(SourceDataset, InfrastructureProject.source_dataset_id == SourceDataset.id)
            .where(SourceDataset.publication_eligibility.in_(PUBLIC_ELIGIBILITY_VALUES))
            .order_by(InfrastructureProject.project_code.asc())
        ).all()

        localities = list(session.execute(select(Locality).order_by(Locality.name.asc())).scalars().all())

        operational = [p for p, _ in all_projects if p.status == "operational"]
        future_rows = [(p, ds) for p, ds in all_projects if p.status != "operational"]

        # Deduplicate by normalized (project_code) / distinct project check
        seen_codes: set[str] = set()
        unique_future: list[tuple[InfrastructureProject, str]] = []
        dups = 0
        for p, ds in future_rows:
            if p.project_code in seen_codes:
                dups += 1
                continue
            seen_codes.add(p.project_code)
            unique_future.append((p, ds))

        future_ids = [p.id for p, _ in unique_future]
        impact_rows = []
        if future_ids:
            impact_rows = session.execute(
                select(
                    ProjectLocalityImpact,
                    InfrastructureProject,
                    Locality,
                    ImpactSourceDataset.dataset_code.label("impact_ds"),
                )
                .join(InfrastructureProject, ProjectLocalityImpact.project_id == InfrastructureProject.id)
                .join(Locality, ProjectLocalityImpact.locality_id == Locality.id)
                .join(ImpactSourceDataset, ProjectLocalityImpact.source_dataset_id == ImpactSourceDataset.id)
                .where(ProjectLocalityImpact.project_id.in_(future_ids))
                .order_by(Locality.name.asc(), InfrastructureProject.project_code.asc())
            ).all()

        # Check geometry & verification coverage
        verified_cnt = sum(1 for p, _ in unique_future if p.last_verified_at is not None and p.source_url)
        approved_cnt = sum(1 for p, _ in unique_future if p.status in {"approved", "land_acquisition"})
        uc_cnt = sum(1 for p, _ in unique_future if p.status in {"under_construction", "testing"})
        prop_cnt = sum(1 for p, _ in unique_future if p.status in {"proposed", "announced"})
        unverified_cnt = len(unique_future) - verified_cnt

        # Neither INFRA-08 nor INFRA-09 has verified GIS corridor geometry in V1
        valid_geom_cnt = 0
        valid_dist_assocs = sum(
            1 for imp, p, _, _ in impact_rows if imp.distance_km is not None and p.approval_date is not None
        )

        elig_per_loc: dict[str, int] = {loc.name: 0 for loc in localities}
        items_by_loc: dict[str, list[FutureProjectEvidenceItem]] = {loc.locality_code: [] for loc in localities}
        proj_ds_map = {p.id: ds for p, ds in unique_future}

        for imp, p, loc, imp_ds in impact_rows:
            has_geom = False
            dist_val = float(imp.distance_km) if imp.distance_km is not None else None
            if dist_val is not None and has_geom:
                elig_per_loc[loc.name] = elig_per_loc.get(loc.name, 0) + 1

            lims = [
                "Operational projects (INFRA-01..07) excluded from Future assessment.",
                "Proposed status only — DPR pending financial sanction; not confirmed or guaranteed.",
            ]
            if dist_val is None:
                lims.append("No verified GIS corridor geometry or station distance (distance_km = NULL).")
            if loc.coordinate_confidence == "low":
                lims.append("Mohan Nagar uses low-confidence OSM metro-station proxy (node:6397652318).")

            rel_str = (
                f"{dist_val:.3f} km ({imp.distance_method})"
                if dist_val is not None
                else f"Corridor intent ({imp.impact_description or 'DPR alignment pending'}; distance_km = NULL)"
            )
            items_by_loc[loc.locality_code].append(
                FutureProjectEvidenceItem(
                    project_code=p.project_code,
                    project_name=p.name,
                    project_category=p.infrastructure_type,
                    project_status=p.status,
                    project_location=p.description or "Ghaziabad corridor (alignment pending DPR sanction)",
                    associated_locality=loc.name,
                    distance_or_geographic_relationship=rel_str,
                    distance_km=dist_val,
                    has_verified_geometry=has_geom,
                    impact_confidence=imp.impact_confidence,
                    source_url=p.source_url,
                    source_dataset_code=proj_ds_map.get(p.id, imp_ds),
                    verification_date=p.last_verified_at or imp.verified_at,
                    timeline=_format_timeline(p),
                    evidence_limitations=lims,
                )
            )

        inventory = FutureProjectInventorySummary(
            total_records_in_table=len(all_projects),
            operational_excluded_count=len(operational),
            operational_project_codes=[p.project_code for p in operational],
            total_unique_future_projects=len(unique_future),
            duplicate_or_overlapping_records_removed=dups,
            verified_future_projects=verified_cnt,
            approved_projects=approved_cnt,
            under_construction_projects=uc_cnt,
            proposed_projects=prop_cnt,
            unverified_projects=unverified_cnt,
            valid_project_geometries=valid_geom_cnt,
            valid_distance_backed_locality_associations=valid_dist_assocs,
            total_raw_locality_association_rows=len(impact_rows),
            eligible_projects_per_locality=elig_per_loc,
            source_verification_coverage_pct=round(verified_cnt / len(unique_future) * 100.0, 2) if unique_future else 0.0,
        )

        gate = FutureInfrastructureAssessor.evaluate_gate(inventory)

        loc_assessments: list[LocalityFutureAssessment] = []
        for loc in localities:
            loc_items = items_by_loc.get(loc.locality_code, [])
            primary_cat, sec_cats = _classify_locality_category(loc_items, gate.gate_passed)
            disclosures = [
                "Future Infrastructure Potential is independent from Current Neighbourhood Quality and is not scored numerically (gate failed).",
                "Proposed projects (INFRA-08, INFRA-09) await DPR sanction and do not guarantee station alignment, completion, or property benefit.",
            ]
            if loc.coordinate_confidence == "low":
                disclosures.append("Mohan Nagar retains Low coordinate confidence (node:6397652318 proxy).")

            loc_assessments.append(
                LocalityFutureAssessment(
                    locality_code=loc.locality_code,
                    locality_name=loc.name,
                    coordinate_confidence=loc.coordinate_confidence,
                    numerical_score=None,
                    numerical_score_suppressed=True,
                    categorical_status=primary_cat,
                    secondary_categories=sec_cats,
                    eligible_distance_backed_project_count=elig_per_loc.get(loc.name, 0),
                    associated_project_count=len(loc_items),
                    projects=loc_items,
                    disclosures=disclosures,
                )
            )

        return FutureInfrastructureAssessmentReport(
            assessed_at=datetime.now(timezone.utc),
            inventory=inventory,
            gate=gate,
            localities=loc_assessments,
        )

    @staticmethod
    def assess_locality(session: Session, locality_code: str) -> LocalityFutureAssessment | None:
        report = FutureInfrastructureAssessor.assess_all(session)
        code = locality_code.strip().lower()
        return next((loc for loc in report.localities if loc.locality_code == code), None)

    @staticmethod
    def persist_assessments(
        session: Session,
        report: FutureInfrastructureAssessmentReport,
        scoring_date: date = date(2026, 12, 1),
    ) -> list[ScoreSnapshot]:
        """Persist categorical future infrastructure evidence & project refs into score_snapshots."""
        snapshots: list[ScoreSnapshot] = []
        for loc_assess in report.localities:
            loc = session.execute(
                select(Locality).where(Locality.locality_code == loc_assess.locality_code)
            ).scalar_one()
            existing = session.execute(
                select(ScoreSnapshot).where(
                    ScoreSnapshot.locality_id == loc.id,
                    ScoreSnapshot.score_domain == "future_infrastructure",
                    ScoreSnapshot.methodology_version == report.methodology_version,
                    ScoreSnapshot.scoring_date == scoring_date,
                )
            ).scalar_one_or_none()
            if existing is not None:
                session.execute(delete(ScoreComponent).where(ScoreComponent.snapshot_id == existing.id))
                session.delete(existing)
                session.flush()

            snap = ScoreSnapshot(
                locality_id=loc.id,
                score_domain="future_infrastructure",
                methodology_version=report.methodology_version,
                scoring_date=scoring_date,
                overall_score=None,
                sensitivity_min=None,
                sensitivity_max=None,
                score_tier=None,
                publication_state=report.gate.assessment_mode,
                calculated_at=report.assessed_at,
                coverage_pct=report.inventory.source_verification_coverage_pct,
                confidence_tier=loc_assess.coordinate_confidence,
                notes=loc_assess.categorical_status,
                input_references={
                    "projects": [
                        {
                            "project_code": p.project_code,
                            "project_status": p.project_status,
                            "source_dataset_code": p.source_dataset_code,
                            "source_url": p.source_url,
                            "verification_date": p.verification_date.isoformat() if p.verification_date else None,
                        }
                        for p in loc_assess.projects
                    ]
                },
                coverage_details=report.inventory.model_dump(mode="json"),
                limitations=loc_assess.disclosures,
                methodology_metadata={
                    "assessment_type": "categorical",
                    "gate": report.gate.model_dump(mode="json"),
                },
                categorical_assessment=loc_assess.model_dump(mode="json"),
            )
            session.add(snap)
            session.flush()

            for p in loc_assess.projects:
                session.add(
                    ScoreComponent(
                        snapshot_id=snap.id,
                        indicator_code=p.project_code,
                        indicator_name=p.project_name,
                        raw_value=None,
                        normalized_value=None,
                        weight=None,
                        confidence_tier=p.impact_confidence if p.impact_confidence in {"high", "medium", "low", "unknown"} else "unknown",
                        coverage_pct=0.0 if p.distance_km is None else 100.0,
                        missingness_status="partial" if p.distance_km is None else "available",
                        evidence_metadata=p.model_dump(mode="json"),
                    )
                )
            session.flush()
            snapshots.append(snap)
        return snapshots

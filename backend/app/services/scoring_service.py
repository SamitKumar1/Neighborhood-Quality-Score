"""Service layer delegating Current Neighbourhood Quality scoring to the V0.1 engine."""

from datetime import date
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.errors import ResourceNotFoundError
from app.models.core import Locality
from app.models.scoring import ScoreSnapshot
from app.scoring.config_loader import load_scoring_spec
from app.scoring.contracts import (
    FutureInfrastructureLocalityEndpointResponse,
    LocalityCoverageResponse,
    LocalityScoreResult,
    ScoreBreakdownResponse,
    ScoreHistoryEntry,
    ScoreHistoryResponse,
)
from app.scoring.engine import CurrentQualityScoringEngine
from app.scoring.future_infrastructure import (
    FutureInfrastructureAssessmentReport,
    FutureInfrastructureAssessor,
    LocalityFutureAssessment,
)
from app.scoring.sensitivity import (
    GeographicUncertaintySummary,
    SensitivitySuiteReport,
    run_geographic_uncertainty,
    run_sensitivity_suite,
)


class ScoringService:
    """Thin service wrapper around CurrentQualityScoringEngine and FutureInfrastructureAssessor."""

    _sensitivity_cache: SensitivitySuiteReport | None = None
    _geo_uncertainty_cache: list[GeographicUncertaintySummary] | None = None

    @staticmethod
    def get_current_score_for_locality(
        session: Session,
        locality_code: str,
        score_as_of_date: date | None = None,
    ) -> LocalityScoreResult:
        engine = CurrentQualityScoringEngine()
        result = engine.evaluate_locality(session, locality_code, score_as_of_date=score_as_of_date)
        if result is None:
            raise ResourceNotFoundError(f"Locality '{locality_code}' not found.")
        return result

    @staticmethod
    def get_current_scores_all(
        session: Session,
        score_as_of_date: date | None = None,
    ) -> list[LocalityScoreResult]:
        engine = CurrentQualityScoringEngine()
        return engine.evaluate_all_localities(session, score_as_of_date=score_as_of_date)

    @staticmethod
    def get_sensitivity_report(session: Session) -> SensitivitySuiteReport:
        if ScoringService._sensitivity_cache is None:
            ScoringService._sensitivity_cache = run_sensitivity_suite(session)
        return ScoringService._sensitivity_cache

    @staticmethod
    def get_geographic_uncertainty_report(session: Session) -> list[GeographicUncertaintySummary]:
        if ScoringService._geo_uncertainty_cache is None:
            configs = [
                (
                    "mohan-nagar",
                    1.0,
                    "1.0 km uniform disk around node:6397652318 Metro proxy covers Mohan Nagar/Rajendra Nagar zone up to Vasundhara border (~0.71 km south).",
                ),
                (
                    "indirapuram",
                    0.5,
                    "0.5 km uniform disk around way:113685210 Windsor Park neighbourhood proxy within central Indirapuram.",
                ),
                (
                    "pratap-vihar",
                    0.5,
                    "0.5 km uniform disk around node:4009531294 locality centroid in Pratap Vihar.",
                ),
            ]
            ScoringService._geo_uncertainty_cache = [
                run_geographic_uncertainty(session, code, radius_km=rad, radius_justification=just, n_draws=500, seed=42)
                for code, rad, just in configs
            ]
        return ScoringService._geo_uncertainty_cache

    @staticmethod
    def get_future_infrastructure_assessment(
        session: Session,
    ) -> FutureInfrastructureAssessmentReport:
        return FutureInfrastructureAssessor.assess_all(session)

    @staticmethod
    def get_future_infrastructure_assessment_for_locality(
        session: Session,
        locality_code: str,
    ) -> LocalityFutureAssessment:
        res = FutureInfrastructureAssessor.assess_locality(session, locality_code)
        if res is None:
            raise ResourceNotFoundError(f"Locality '{locality_code}' not found.")
        return res

    @staticmethod
    def get_current_quality_breakdown(
        session: Session,
        locality_code: str,
        score_as_of_date: date | None = None,
    ) -> ScoreBreakdownResponse:
        res = ScoringService.get_current_score_for_locality(session, locality_code, score_as_of_date=score_as_of_date)
        return ScoreBreakdownResponse(
            locality_code=res.locality_code,
            locality_name=res.locality_name,
            methodology_version=res.methodology_version,
            score_as_of_date=res.score_as_of_date,
            calculated_at=res.calculated_at,
            publication_state=res.publication_state,
            central_score=res.central_score,
            sensitivity_min=res.sensitivity_min,
            sensitivity_max=res.sensitivity_max,
            included_domains=[d.domain_id for d in res.domains if d.available],
            excluded_indicators=res.excluded_domains_status,
            domain_contributions=res.domains,
            indicator_contributions=[ind for d in res.domains for ind in d.indicators],
        )

    @staticmethod
    def get_current_quality_history(
        session: Session,
        locality_code: str,
        score_domain: str | None = None,
    ) -> ScoreHistoryResponse:
        code = locality_code.strip().lower()
        loc = session.execute(select(Locality).where(Locality.locality_code == code)).scalar_one_or_none()
        if loc is None:
            raise ResourceNotFoundError(f"Locality '{locality_code}' not found.")

        filters = [ScoreSnapshot.locality_id == loc.id]
        if score_domain:
            filters.append(ScoreSnapshot.score_domain == score_domain)

        rows = session.execute(
            select(ScoreSnapshot)
            .where(*filters)
            .order_by(ScoreSnapshot.scoring_date.desc(), ScoreSnapshot.methodology_version.desc())
        ).scalars().all()

        return ScoreHistoryResponse(
            locality_code=loc.locality_code,
            locality_name=loc.name,
            count=len(rows),
            snapshots=[
                ScoreHistoryEntry(
                    snapshot_id=str(r.id),
                    score_domain=r.score_domain,
                    methodology_version=r.methodology_version,
                    scoring_date=r.scoring_date,
                    overall_score=float(r.overall_score) if r.overall_score is not None else None,
                    sensitivity_min=float(r.sensitivity_min) if r.sensitivity_min is not None else None,
                    sensitivity_max=float(r.sensitivity_max) if r.sensitivity_max is not None else None,
                    score_tier=r.score_tier,
                    publication_state=r.publication_state,
                    coverage_pct=float(r.coverage_pct) if r.coverage_pct is not None else None,
                    confidence_tier=r.confidence_tier,
                    calculated_at=r.calculated_at or r.created_at,
                    notes=r.notes,
                )
                for r in rows
            ],
        )

    @staticmethod
    def get_future_infrastructure_endpoint_response(
        session: Session,
        locality_code: str,
    ) -> FutureInfrastructureLocalityEndpointResponse:
        report = FutureInfrastructureAssessor.assess_all(session)
        code = locality_code.strip().lower()
        loc_res = next((l for l in report.localities if l.locality_code == code), None)
        if loc_res is None:
            raise ResourceNotFoundError(f"Locality '{locality_code}' not found.")

        reason = (
            " ".join(report.gate.failure_reasons)
            if not report.gate.gate_passed
            else "Data-sufficiency gate passed; separate numeric scoring authorization pending."
        )
        return FutureInfrastructureLocalityEndpointResponse(
            locality_code=loc_res.locality_code,
            locality_name=loc_res.locality_name,
            coordinate_confidence=loc_res.coordinate_confidence,
            methodology_version=report.methodology_version,
            assessment_type="categorical" if not report.gate.numerical_score_allowed else "numeric",
            numerical_score=None,
            numerical_score_suppressed=loc_res.numerical_score_suppressed,
            categorical_status=loc_res.categorical_status,
            secondary_categories=loc_res.secondary_categories,
            data_sufficiency_gate=report.gate.model_dump(mode="json"),
            project_inventory_coverage=report.inventory.model_dump(mode="json"),
            locality_association_count=loc_res.associated_project_count,
            eligible_distance_backed_count=loc_res.eligible_distance_backed_project_count,
            projects=[p.model_dump(mode="json") for p in loc_res.projects],
            disclosures=loc_res.disclosures,
            reason=reason,
        )

    @staticmethod
    def get_methodology_spec() -> dict[str, Any]:
        spec = load_scoring_spec()
        return spec.model_dump(mode="json")

    @staticmethod
    def get_locality_coverage(
        session: Session,
        locality_code: str,
        score_as_of_date: date | None = None,
    ) -> LocalityCoverageResponse:
        res = ScoringService.get_current_score_for_locality(session, locality_code, score_as_of_date=score_as_of_date)
        return LocalityCoverageResponse(
            locality_code=res.locality_code,
            locality_name=res.locality_name,
            coordinate_confidence=res.coordinate_confidence,
            methodology_version=res.methodology_version,
            score_as_of_date=res.score_as_of_date,
            publication_state=res.publication_state,
            coverage=res.coverage,
            excluded_indicators=res.excluded_domains_status,
            limitations=res.suppression.limitations,
        )

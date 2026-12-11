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
from app.services.publication_policy import PublicationPolicy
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
    _score_cache: dict[tuple[str, date | None], LocalityScoreResult] = {}
    _all_scores_cache: dict[date | None, list[LocalityScoreResult]] = {}

    @staticmethod
    def clear_caches() -> None:
        """Invalidate in-memory analytical caches after runtime kill-switch or data changes."""
        ScoringService._sensitivity_cache = None
        ScoringService._geo_uncertainty_cache = None
        ScoringService._score_cache.clear()
        ScoringService._all_scores_cache.clear()

    @staticmethod
    def _apply_runtime_overrides(session: Session, result: LocalityScoreResult) -> LocalityScoreResult:
        """Apply DB-backed kill-switch overrides without requiring redeployment."""
        loc_overrides = PublicationPolicy.get_suppressed_locality_scores(session)
        ind_overrides = PublicationPolicy.get_suppressed_indicators(session, result.locality_code)

        if result.locality_code in loc_overrides:
            reason = loc_overrides[result.locality_code]
            result.publication_state = "SCORE_SUPPRESSED"
            result.central_score = None
            result.central_score_exact = None
            result.sensitivity_min = None
            result.sensitivity_max = None
            result.score_tier = None
            result.suppression.score_suppressed = True
            result.suppression.publication_state = "SCORE_SUPPRESSED"
            if reason not in result.suppression.reasons:
                result.suppression.reasons.append(f"Runtime publication override: {reason}")
            if reason not in result.suppression.limitations:
                result.suppression.limitations.append(f"Score suppressed via publication control: {reason}")
            result.explanation.summary = (
                f"Current Quality Score for {result.locality_name} is SUPPRESSED: {reason}"
            )
            return result

        if ind_overrides:
            suppressed_any_mandatory = False
            for dom in result.domains:
                for ind in dom.indicators:
                    if ind.indicator_id in ind_overrides:
                        reason = ind_overrides[ind.indicator_id]
                        ind.available = False
                        ind.raw_value = None
                        ind.normalized_value = None
                        ind.effective_weight = 0.0
                        ind.validation_status = "suppressed"
                        ind.missingness_status = "RESTRICTED_PUBLICATION"
                        ind.limitations.append(f"Suppressed via publication control: {reason}")
                        if dom.domain_id in ("air_quality", "green_environment", "education", "healthcare", "operational_transit"):
                            suppressed_any_mandatory = True
                if any(i.indicator_id in ind_overrides for i in dom.indicators):
                    if not any(i.available for i in dom.indicators):
                        dom.available = False
                        dom.score = None
                        dom.weighted_contribution = 0.0
                        dom.validation_status = "suppressed"
            if suppressed_any_mandatory:
                result.publication_state = "SCORE_SUPPRESSED"
                result.central_score = None
                result.central_score_exact = None
                result.sensitivity_min = None
                result.sensitivity_max = None
                result.score_tier = None
                result.suppression.score_suppressed = True
                result.suppression.publication_state = "SCORE_SUPPRESSED"
                result.suppression.reasons.append("One or more indicators suppressed via runtime publication control.")
                result.explanation.summary = (
                    f"Current Quality Score for {result.locality_name} is SUPPRESSED due to runtime indicator hold."
                )
        return result

    @staticmethod
    def get_current_score_for_locality(
        session: Session,
        locality_code: str,
        score_as_of_date: date | None = None,
    ) -> LocalityScoreResult:
        cache_key = (locality_code.strip().lower(), score_as_of_date)
        cached = ScoringService._score_cache.get(cache_key)
        if cached is None:
            engine = CurrentQualityScoringEngine()
            result = engine.evaluate_locality(session, locality_code, score_as_of_date=score_as_of_date)
            if result is None:
                raise ResourceNotFoundError(f"Locality '{locality_code}' not found.")
            ScoringService._score_cache[cache_key] = result
            cached = result
        return ScoringService._apply_runtime_overrides(session, cached.model_copy(deep=True))

    @staticmethod
    def get_current_scores_all(
        session: Session,
        score_as_of_date: date | None = None,
    ) -> list[LocalityScoreResult]:
        results = ScoringService._all_scores_cache.get(score_as_of_date)
        if results is None:
            engine = CurrentQualityScoringEngine()
            results = engine.evaluate_all_localities(session, score_as_of_date=score_as_of_date)
            ScoringService._all_scores_cache[score_as_of_date] = results
        return [ScoringService._apply_runtime_overrides(session, r.model_copy(deep=True)) for r in results]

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

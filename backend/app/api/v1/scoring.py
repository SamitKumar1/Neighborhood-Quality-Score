"""Current Quality and Future Infrastructure assessment endpoints (delegates strictly to ScoringService)."""

from datetime import date
from typing import Any

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.scoring.contracts import (
    FutureInfrastructureLocalityEndpointResponse,
    LocalityCoverageResponse,
    LocalityScoreResult,
    ScoreBreakdownResponse,
    ScoreHistoryResponse,
)
from app.scoring.future_infrastructure import (
    FutureInfrastructureAssessmentReport,
    LocalityFutureAssessment,
)
from app.scoring.sensitivity import (
    GeographicUncertaintySummary,
    SensitivitySuiteReport,
)
from app.services.scoring_service import ScoringService

router = APIRouter(tags=["scoring"])


@router.get(
    "/scores/current",
    response_model=list[LocalityScoreResult],
    summary="Compute V0.1 Current Neighbourhood Quality scores for all canonical localities",
)
def get_all_current_scores(
    score_as_of_date: date | None = Query(default=None, description="Optional score-as-of date (YYYY-MM-DD)"),
    db: Session = Depends(get_db),
) -> list[LocalityScoreResult]:
    """Return V0.1 Current Quality scores, sensitivity ranges, and disclosures for all 5 localities."""
    return ScoringService.get_current_scores_all(db, score_as_of_date=score_as_of_date)


@router.get(
    "/localities/{locality_id}/current-score",
    response_model=LocalityScoreResult,
    summary="Compute V0.1 Current Neighbourhood Quality score for one locality",
)
def get_locality_current_score(
    locality_id: str,
    score_as_of_date: date | None = Query(default=None, description="Optional score-as-of date (YYYY-MM-DD)"),
    db: Session = Depends(get_db),
) -> LocalityScoreResult:
    """Return V0.1 Current Quality score, domain breakdown, sensitivity range, and limitations."""
    return ScoringService.get_current_score_for_locality(
        db, locality_id, score_as_of_date=score_as_of_date
    )


@router.get(
    "/scores/future",
    response_model=FutureInfrastructureAssessmentReport,
    summary="Evaluate Future Infrastructure data-sufficiency gate and categorical locality summaries",
)
def get_future_infrastructure_assessment(
    db: Session = Depends(get_db),
) -> FutureInfrastructureAssessmentReport:
    """Return Future Infrastructure inventory, sufficiency gate decision, and categorical summaries."""
    return ScoringService.get_future_infrastructure_assessment(db)


@router.get(
    "/localities/{locality_id}/future-assessment",
    response_model=LocalityFutureAssessment,
    summary="Get Future Infrastructure categorical evidence summary for one locality",
)
def get_locality_future_assessment(
    locality_id: str,
    db: Session = Depends(get_db),
) -> LocalityFutureAssessment:
    """Return categorical Future Infrastructure assessment (numerical score suppressed if gate fails)."""
    return ScoringService.get_future_infrastructure_assessment_for_locality(db, locality_id)


@router.get(
    "/scores/sensitivity",
    response_model=SensitivitySuiteReport,
    summary="Get V0.1 weight, normalization, and ranking stability sensitivity analysis",
)
def get_sensitivity_analysis(db: Session = Depends(get_db)) -> SensitivitySuiteReport:
    """Return multi-scenario sensitivity ranges, rank frequencies, and weight drivers."""
    return ScoringService.get_sensitivity_report(db)


@router.get(
    "/scores/geographic-uncertainty",
    response_model=list[GeographicUncertaintySummary],
    summary="Get N=500 Monte Carlo geographic uncertainty results for proxy localities",
)
def get_geographic_uncertainty(db: Session = Depends(get_db)) -> list[GeographicUncertaintySummary]:
    """Return reproducible WGS84 geodesic perturbation distributions for Mohan Nagar and peers."""
    return ScoringService.get_geographic_uncertainty_report(db)


@router.get(
    "/scores/current-quality/{locality_id}",
    response_model=LocalityScoreResult,
    summary="Get Current Neighbourhood Quality score, sensitivity range, and metadata for one locality",
)
def get_current_quality_score(
    locality_id: str,
    score_as_of_date: date | None = Query(default=None, description="Optional score-as-of date (YYYY-MM-DD)"),
    db: Session = Depends(get_db),
) -> LocalityScoreResult:
    """Task 5.6 canonical Current Quality Score endpoint (delegates strictly to ScoringService)."""
    return ScoringService.get_current_score_for_locality(db, locality_id, score_as_of_date=score_as_of_date)


@router.get(
    "/scores/current-quality/{locality_id}/breakdown",
    response_model=ScoreBreakdownResponse,
    summary="Get domain and indicator contributions breakdown for one locality",
)
def get_current_quality_breakdown(
    locality_id: str,
    score_as_of_date: date | None = Query(default=None, description="Optional score-as-of date (YYYY-MM-DD)"),
    db: Session = Depends(get_db),
) -> ScoreBreakdownResponse:
    """Return indicator/domain contributions, raw inputs, and excluded indicators."""
    return ScoringService.get_current_quality_breakdown(db, locality_id, score_as_of_date=score_as_of_date)


@router.get(
    "/scores/current-quality/{locality_id}/history",
    response_model=ScoreHistoryResponse,
    summary="Get persisted versioned score history for one locality",
)
def get_current_quality_history(
    locality_id: str,
    score_domain: str | None = Query(default=None, description="Optional filter: current_quality or future_infrastructure"),
    db: Session = Depends(get_db),
) -> ScoreHistoryResponse:
    """Return persisted historical score snapshots preserving previous methodology versions."""
    return ScoringService.get_current_quality_history(db, locality_id, score_domain=score_domain)


@router.get(
    "/scores/future-infrastructure/{locality_id}",
    response_model=FutureInfrastructureLocalityEndpointResponse,
    summary="Get Future Infrastructure categorical or numeric assessment for one locality",
)
def get_future_infrastructure_score_endpoint(
    locality_id: str,
    db: Session = Depends(get_db),
) -> FutureInfrastructureLocalityEndpointResponse:
    """Return categorical assessment, data-sufficiency gate result, and project evidence."""
    return ScoringService.get_future_infrastructure_endpoint_response(db, locality_id)


@router.get(
    "/scoring/methodology",
    summary="Get frozen V0.1 scoring methodology specification",
)
def get_scoring_methodology() -> dict[str, Any]:
    """Return machine-readable V0.1 methodology weights, anchors, temporal rules, and gates."""
    return ScoringService.get_methodology_spec()


@router.get(
    "/scoring/coverage/{locality_id}",
    response_model=LocalityCoverageResponse,
    summary="Get domain/indicator coverage and limitations for one locality",
)
def get_scoring_coverage(
    locality_id: str,
    score_as_of_date: date | None = Query(default=None, description="Optional score-as-of date (YYYY-MM-DD)"),
    db: Session = Depends(get_db),
) -> LocalityCoverageResponse:
    """Return coverage percentages, mandatory checks, excluded indicators, and caveats."""
    return ScoringService.get_locality_coverage(db, locality_id, score_as_of_date=score_as_of_date)

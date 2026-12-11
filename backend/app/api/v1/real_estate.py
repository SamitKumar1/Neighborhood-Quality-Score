"""Track A public-eligible Real Estate Market Context & Phase 6 Methodology APIs.

Strictly enforces Gate 1 (Track A Public Product / Track B Internal Research):
- Exposes only publicly eligible city-level benchmarks (NHB RESIDEX Ghaziabad, RBI HPI Delhi)
  and publicly eligible infrastructure project milestones.
- Never exposes gated 99acres asking prices, derived locality appreciation, or deferred ML predictions.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.repositories.indicator_repository import IndicatorRepository
from app.schemas.indicators import MarketBenchmarkOut
from app.services.locality_service import LocalityService
from app.services.publication_policy import PUBLIC_ELIGIBILITY_VALUES, PublicationPolicy

router = APIRouter(prefix="/real-estate", tags=["real-estate"])


@router.get(
    "/market-benchmarks",
    summary="List publication-eligible city-level real-estate market benchmarks",
)
def get_market_benchmarks(db: Session = Depends(get_db)) -> dict:
    """Return city-level NHB RESIDEX (Ghaziabad) and RBI HPI (Delhi) benchmarks only."""
    restricted = PublicationPolicy.get_restricted_dataset_codes(db)
    raw = IndicatorRepository.get_market_benchmarks(db, limit=250)
    eligible = [
        MarketBenchmarkOut(
            provider=mb.provider,
            index_name=mb.index_name,
            geographic_area=mb.geographic_area,
            geographic_resolution=mb.geographic_resolution,
            index_type=mb.index_type,
            base_year=mb.base_year,
            observation_quarter=mb.observation_quarter,
            index_value=float(mb.index_value) if mb.index_value is not None else None,
            source_dataset_code=ds_code,
        )
        for mb, ds_code in raw
        if ds_code not in restricted
    ]
    return {
        "publication_track": "Track A (Public Product)",
        "geographic_warning": (
            "City-level market indices only (Ghaziabad and Delhi). "
            "Must not be presented as locality-level prices."
        ),
        "locality_asking_prices_exposed": False,
        "count": len(eligible),
        "market_benchmarks": [b.model_dump() for b in eligible],
    }


@router.get(
    "/methodology",
    summary="Get Phase 6 publication track, backtest status, and ML deferral status",
)
def get_phase6_methodology() -> dict:
    """Return Phase 6 governance, Gate 1-5 status, and independence guarantees."""
    return {
        "phase": "Phase 6 — Historical Market Analysis, Infrastructure Backtest & Growth Outlook",
        "publication_track": "Track A (Public Product) + Track B (Internal Research)",
        "independent_from_phase5": True,
        "locality_asking_prices_status": {
            "dataset_code": "99acres_asking_prices_v1",
            "publication_eligibility": "gated_pending_licensing",
            "public_api_exposed": False,
        },
        "infrastructure_backtest_status": {
            "status": "completed_internal_research",
            "primary_event": "INFRA-04 (Namo Bharat RRTS Priority Section, operational 2023-Q4)",
            "verdict": "negative_inconclusive",
            "reason": (
                "Pre-trend divergence and a spurious +7.464 pp balanced placebo DID in 2022-Q4 "
                "prohibit any causal claim that infrastructure proximity drove excess appreciation."
            ),
        },
        "growth_outlook_ml_status": {
            "gate4_status": "DEFERRED_FAILED_THRESHOLDS",
            "publication_classification": "Experimental / Research Appendix (No numerical outlook published)",
            "ridge_status": "DEFERRED",
            "xgboost_status": "INELIGIBLE_NOT_ATTEMPTED",
            "summary": (
                "Insufficient independent historical data (5 localities, 19 complete quarters, "
                "15 non-overlapping 4Q excess windows vs 200-row / 10-locality / 50-window thresholds)."
            ),
        },
    }


@router.get(
    "/{locality_id}/infrastructure-milestones",
    summary="Get publicly eligible dated infrastructure milestones for a locality",
)
def get_locality_infrastructure_milestones(
    locality_id: str,
    db: Session = Depends(get_db),
) -> dict:
    """Return dated official infrastructure milestones and straight-line proximity only."""
    loc = LocalityService.get_locality_or_404(db, locality_id)

    rows = db.execute(
        text(
            """
            SELECT p.project_code, p.name, p.status, p.announcement_date,
                   p.construction_start_date, p.expected_operational_date,
                   p.actual_operational_date, i.distance_km, i.impact_type,
                   sd.dataset_code AS source_dataset_code
            FROM project_locality_impact i
            JOIN infrastructure_projects p ON p.id = i.project_id
            JOIN source_datasets sd ON sd.id = p.source_dataset_id
            WHERE i.locality_id = :loc_id
              AND sd.publication_eligibility = ANY(:pub_vals)
            ORDER BY p.project_code
            """
        ),
        {"loc_id": loc.id, "pub_vals": list(PUBLIC_ELIGIBILITY_VALUES)},
    ).fetchall()

    milestones = [
        {
            "project_code": r.project_code,
            "name": r.name,
            "status": r.status,
            "announcement_date": r.announcement_date.isoformat() if r.announcement_date else None,
            "construction_start_date": r.construction_start_date.isoformat() if r.construction_start_date else None,
            "expected_operational_date": r.expected_operational_date,
            "actual_operational_date": r.actual_operational_date.isoformat() if r.actual_operational_date else None,
            "distance_km": float(r.distance_km) if r.distance_km is not None else None,
            "impact_type": r.impact_type,
            "source_dataset_code": r.source_dataset_code,
        }
        for r in rows
    ]

    return {
        "locality_id": str(loc.id),
        "locality_code": loc.locality_code,
        "locality_name": loc.name,
        "publication_track": "Track A (Public Product)",
        "causal_interpretation_warning": (
            "Proximity and milestone dates are descriptive evidence only; internal backtesting "
            "did not establish a causal appreciation effect."
        ),
        "milestones": milestones,
    }

"""Explanation generator translating V0.1 domain/scenario outputs into transparent disclosures."""

from typing import Any

from app.scoring.config_loader import ScoringSpec
from app.scoring.contracts import (
    CoverageEvaluation,
    DomainScoreResult,
    ScenarioScoreResult,
    ScoringExplanation,
    SuppressionDecision,
)


def generate_explanation(
    locality_name: str,
    central_score: int | None,
    sensitivity_min: int | None,
    sensitivity_max: int | None,
    score_tier: str | None,
    domain_results: list[DomainScoreResult],
    coverage: CoverageEvaluation,
    suppression: SuppressionDecision,
    scenarios: list[ScenarioScoreResult],
    excluded_notes: dict[str, str],
    spec: ScoringSpec,
) -> ScoringExplanation:
    """Build structured explanation, seasonal AQI context, and mandatory scope disclosures."""
    avail_domains = [d for d in domain_results if d.available and d.raw_score is not None]
    strongest = max(avail_domains, key=lambda d: d.raw_score or -1.0).domain_name if avail_domains else None
    weakest = min(avail_domains, key=lambda d: d.raw_score or 999.0).domain_name if avail_domains else None

    aqi_dom = next((d for d in domain_results if d.domain_id == "air_quality"), None)
    aqi_profile: dict[str, Any] | None = None
    if aqi_dom and aqi_dom.indicators:
        det = aqi_dom.indicators[0].intermediate_details
        if det:
            aqi_profile = {
                "station_name": det.get("station_name"),
                "station_distance_km": det.get("station_distance_km"),
                "equal_season_aqi": det.get("equal_season_aqi"),
                "seasonal_mean_aqi": det.get("seasonal_mean_aqi"),
                "seasonal_pct_gt_300": det.get("seasonal_pct_gt_300"),
                "severe_pm25_exceedance_days": det.get("severe_pm25_exceedance_days"),
            }

    if suppression.score_suppressed:
        summary = (
            f"Current Quality Score for {locality_name} is SUPPRESSED ({suppression.publication_state}): "
            + " ".join(suppression.reasons)
        )
        sens_summary = "Sensitivity range suppressed because mandatory score eligibility checks failed."
    else:
        spread = (sensitivity_max - sensitivity_min) if (sensitivity_min is not None and sensitivity_max is not None) else 0
        summary = (
            f"{locality_name} achieves a V1 central reference score of {central_score}/100 ({score_tier} tier) "
            f"with scenario sensitivity range [{sensitivity_min}–{sensitivity_max}] across {coverage.available_domain_count}/{coverage.total_v1_domains} V1 domains. "
            f"Strongest domain: {strongest}; weakest domain: {weakest}."
        )
        sens_summary = (
            f"Across {len(scenarios)} approved methodology scenarios (S0–S4), scores span [{sensitivity_min}–{sensitivity_max}] "
            f"(spread {spread} pts). This is a scenario sensitivity range, not a statistical confidence interval."
        )

    scope_disclosure = spec.assessments["current_quality"]["required_scope_disclosure"]
    return ScoringExplanation(
        summary=summary,
        strongest_domain=strongest,
        weakest_domain=weakest,
        aqi_seasonal_profile=aqi_profile,
        sensitivity_summary=sens_summary,
        mandatory_scope_disclosure=scope_disclosure,
        key_limitations=suppression.limitations,
        excluded_domains=excluded_notes,
    )

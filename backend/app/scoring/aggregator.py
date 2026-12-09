"""Separated weight application, domain aggregation, coverage, suppression, and overall scoring."""

from app.scoring.config_loader import DomainSpec, ScenarioSpec, ScoringSpec
from app.scoring.contracts import (
    CoverageEvaluation,
    DomainScoreResult,
    IndicatorCalculationResult,
    ScenarioScoreResult,
    SuppressionDecision,
)


def apply_weights_and_aggregate_domains(
    indicator_results: list[IndicatorCalculationResult],
    spec: ScoringSpec,
    scenario: ScenarioSpec | None = None,
) -> list[DomainScoreResult]:
    """Apply intra-domain weights (with supporting fallback) and aggregate domain scores."""
    by_id = {r.indicator_id: r for r in indicator_results}
    policy = spec.missingness_and_coverage_policy
    mandatory_domains = set(policy["mandatory_domains"])
    domain_rules = policy["domain_rules"]

    domain_results: list[DomainScoreResult] = []
    for dom_spec in spec.domains:
        dom_id = dom_spec.domain_id
        dom_weight = scenario.weights[dom_id] if scenario else dom_spec.weight
        rules = domain_rules[dom_id]
        mandatory_inds = set(rules["mandatory_indicators"])

        dom_inds = [by_id[ref.indicator_id] for ref in dom_spec.indicators]
        missing_mandatory = [r for r in dom_inds if r.indicator_id in mandatory_inds and not r.available]
        avail_inds = [r for r in dom_inds if r.available and r.normalized_value is not None]

        if missing_mandatory or not avail_inds:
            # Domain fails mandatory indicator rule -> suppressed, never zero-imputed
            miss_status = (
                missing_mandatory[0].missingness_status
                if missing_mandatory and missing_mandatory[0].missingness_status
                else "INSUFFICIENT_COVERAGE"
            )
            lims = []
            for r in dom_inds:
                lims.extend(r.limitations)
            domain_results.append(
                DomainScoreResult(
                    domain_id=dom_id,
                    domain_name=dom_spec.name,
                    available=False,
                    is_mandatory=dom_id in mandatory_domains,
                    raw_score=None,
                    rounded_score=None,
                    base_weight=dom_weight,
                    effective_weight=0.0,
                    weighted_contribution=None,
                    validation_status="suppressed",
                    missingness_status=miss_status,
                    indicators=dom_inds,
                    limitations=list(dict.fromkeys(lims)),
                )
            )
            continue

        # Compute intra-domain weights (supporting sub-indicator fallback if needed)
        renorm_intra = len(avail_inds) < len(dom_inds)
        if renorm_intra:
            avail_intra_sum = sum(
                ref.intra_domain_weight
                for ref in dom_spec.indicators
                if by_id[ref.indicator_id].available
            )
        else:
            avail_intra_sum = 1.0

        updated_inds: list[IndicatorCalculationResult] = []
        dom_raw_score = 0.0
        dom_lims: list[str] = []
        has_limitations = renorm_intra

        for ref in dom_spec.indicators:
            ind_res = by_id[ref.indicator_id].model_copy(deep=True)
            if ind_res.available and ind_res.normalized_value is not None:
                intra_w = ref.intra_domain_weight / avail_intra_sum if renorm_intra else ref.intra_domain_weight
                ind_res.effective_weight = round(dom_weight * intra_w, 6)
                ind_res.weighted_contribution = round(intra_w * ind_res.normalized_value, 6)
                dom_raw_score += intra_w * ind_res.normalized_value
                if ind_res.validation_status == "valid_with_limitations":
                    has_limitations = True
            else:
                ind_res.effective_weight = 0.0
                ind_res.weighted_contribution = None
                dom_lims.append(
                    f"Supporting indicator '{ind_res.indicator_id}' unavailable; intra-domain weight shifted to mandatory indicator."
                )
            dom_lims.extend(ind_res.limitations)
            updated_inds.append(ind_res)

        domain_results.append(
            DomainScoreResult(
                domain_id=dom_id,
                domain_name=dom_spec.name,
                available=True,
                is_mandatory=dom_id in mandatory_domains,
                raw_score=round(dom_raw_score, 4),
                rounded_score=round(dom_raw_score),
                base_weight=dom_weight,
                effective_weight=dom_weight,
                weighted_contribution=round(dom_weight * dom_raw_score, 4),
                renormalized=renorm_intra,
                validation_status="valid_with_limitations" if has_limitations else "valid",
                indicators=updated_inds,
                limitations=list(dict.fromkeys(dom_lims)),
            )
        )

    return domain_results


def evaluate_coverage(
    domain_results: list[DomainScoreResult],
    spec: ScoringSpec,
) -> CoverageEvaluation:
    """Evaluate domain/indicator coverage and mandatory-domain requirements."""
    policy = spec.missingness_and_coverage_policy
    total_doms = int(policy["total_v1_domains"])
    total_inds = int(policy["total_v1_indicators"])

    avail_doms = [d for d in domain_results if d.available]
    missing_mand = [d.domain_id for d in domain_results if d.is_mandatory and not d.available]
    missing_non_mand = [d.domain_id for d in domain_results if not d.is_mandatory and not d.available]

    avail_ind_count = sum(1 for d in domain_results for i in d.indicators if i.available)
    renorm_policy = policy["renormalization_policy"]
    can_renorm = (
        not missing_mand
        and len(missing_non_mand) == 1
        and renorm_policy["allow_renormalization_for_single_non_mandatory_domain"]
        and len(avail_doms) >= int(policy["minimum_domain_coverage_count"])
        and avail_ind_count >= int(policy["minimum_indicator_coverage_count"])
    )

    renorm_note = None
    if can_renorm:
        renorm_note = (
            f"Non-mandatory domain '{missing_non_mand[0]}' unavailable; remaining 4 domains "
            f"proportionally renormalized. {renorm_policy['semantic_shift_note']}"
        )

    return CoverageEvaluation(
        available_domain_count=len(avail_doms),
        total_v1_domains=total_doms,
        domain_coverage_pct=round(len(avail_doms) / total_doms * 100.0, 2),
        available_indicator_count=avail_ind_count,
        total_v1_indicators=total_inds,
        indicator_coverage_pct=round(avail_ind_count / total_inds * 100.0, 2),
        mandatory_domains_passed=(len(missing_mand) == 0),
        missing_mandatory_domains=missing_mand,
        missing_non_mandatory_domains=missing_non_mand,
        renormalization_applied=can_renorm,
        renormalization_note=renorm_note,
    )


def apply_domain_renormalization(
    domain_results: list[DomainScoreResult],
    coverage: CoverageEvaluation,
) -> list[DomainScoreResult]:
    """Proportionally rescale remaining domain weights ONLY when coverage policy allows."""
    if not coverage.renormalization_applied:
        return domain_results

    avail_weight_sum = sum(d.base_weight for d in domain_results if d.available)
    if avail_weight_sum <= 0:
        return domain_results

    rescaled: list[DomainScoreResult] = []
    for dom in domain_results:
        d_copy = dom.model_copy(deep=True)
        if d_copy.available and d_copy.raw_score is not None:
            new_w = d_copy.base_weight / avail_weight_sum
            d_copy.effective_weight = round(new_w, 6)
            d_copy.weighted_contribution = round(new_w * d_copy.raw_score, 4)
            d_copy.renormalized = True
            d_copy.validation_status = "valid_with_limitations"
            for ind in d_copy.indicators:
                if ind.available:
                    ind.effective_weight = round(ind.effective_weight / avail_weight_sum, 6)
        rescaled.append(d_copy)
    return rescaled


def evaluate_suppression(
    domain_results: list[DomainScoreResult],
    coverage: CoverageEvaluation,
    coordinate_confidence: str,
    sensitivity_spread: int | None,
    spec: ScoringSpec,
) -> SuppressionDecision:
    """Determine publication state and whether numerical score must be suppressed."""
    policy = spec.missingness_and_coverage_policy
    min_doms = int(policy["minimum_domain_coverage_count"])
    min_inds = int(policy["minimum_indicator_coverage_count"])
    max_spread = int(spec.sensitivity_scenarios["max_central_spread_before_band_only"])

    reasons: list[str] = []
    if not coverage.mandatory_domains_passed:
        reasons.append(
            f"Mandatory domain(s) failed coverage/eligibility: {', '.join(coverage.missing_mandatory_domains)}."
        )
    if coverage.available_domain_count < min_doms:
        reasons.append(
            f"Available V1 domains ({coverage.available_domain_count}/{coverage.total_v1_domains}) below minimum ({min_doms})."
        )
    if coverage.available_indicator_count < min_inds:
        reasons.append(
            f"Available V1 indicators ({coverage.available_indicator_count}/{coverage.total_v1_indicators}) below minimum ({min_inds})."
        )

    if reasons:
        return SuppressionDecision(
            publication_state="SCORE_SUPPRESSED",
            score_suppressed=True,
            band_only=False,
            reasons=reasons,
            limitations=[lim for d in domain_results for lim in d.limitations],
        )

    limitations: list[str] = []
    for d in domain_results:
        limitations.extend(d.limitations)
    if coverage.renormalization_note:
        limitations.append(coverage.renormalization_note)

    has_limitation_status = any(d.validation_status == "valid_with_limitations" for d in domain_results)
    band_only = sensitivity_spread is not None and sensitivity_spread > max_spread
    if band_only:
        limitations.append(
            f"Scenario sensitivity spread ({sensitivity_spread} pts) exceeds {max_spread}-pt stability threshold; present tier/band primarily."
        )

    if has_limitation_status or coverage.renormalization_applied or coordinate_confidence.lower() == "low" or band_only:
        return SuppressionDecision(
            publication_state="SCORE_AVAILABLE_WITH_LIMITATIONS",
            score_suppressed=False,
            band_only=band_only,
            reasons=[],
            limitations=list(dict.fromkeys(limitations)),
        )

    return SuppressionDecision(
        publication_state="SCORE_AVAILABLE",
        score_suppressed=False,
        band_only=False,
        reasons=[],
        limitations=list(dict.fromkeys(limitations)),
    )


def compute_overall_from_domains(domain_results: list[DomainScoreResult]) -> float | None:
    """Sum weighted contributions over available domains (never zero-imputing suppressed domains)."""
    avail = [d for d in domain_results if d.available and d.raw_score is not None]
    if not avail:
        return None
    return sum(d.effective_weight * d.raw_score for d in avail if d.raw_score is not None)


def assign_score_tier(score_int: int | None, spec: ScoringSpec) -> str | None:
    if score_int is None:
        return None
    for t in spec.score_tiers:
        if t.min_score <= score_int <= t.max_score:
            return t.tier
    return None

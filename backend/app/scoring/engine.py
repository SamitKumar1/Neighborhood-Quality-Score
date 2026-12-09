"""Main V0.1 Current Neighbourhood Quality scoring engine orchestrator & persistence."""

from datetime import date, datetime, timezone

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models.core import Locality
from app.models.scoring import ScoreComponent, ScoreSnapshot
from app.scoring.aggregator import (
    apply_domain_renormalization,
    apply_weights_and_aggregate_domains,
    assign_score_tier,
    compute_overall_from_domains,
    evaluate_coverage,
    evaluate_suppression,
)
from app.scoring.config_loader import ScenarioSpec, ScoringSpec, load_scoring_spec
from app.scoring.contracts import (
    IndicatorCalculationResult,
    LocalityInputBundle,
    LocalityScoreResult,
    ScenarioScoreResult,
)
from app.scoring.explainer import generate_explanation
from app.scoring.input_retriever import ScoringInputRetriever
from app.scoring.normalizer import (
    compute_accessibility_indicator,
    compute_aqi_indicator,
    compute_ndvi_indicator,
)
from app.scoring.validators import (
    validate_geographic_eligibility,
    validate_input_eligibility,
    validate_temporal_coverage,
)


class CurrentQualityScoringEngine:
    """Configuration-driven V0.1 Current Neighbourhood Quality scoring engine."""

    def __init__(self, spec: ScoringSpec | None = None):
        self.spec = spec or load_scoring_spec()

    def _evaluate_indicator(
        self,
        indicator_id: str,
        bundle: LocalityInputBundle,
        scenario: ScenarioSpec,
    ) -> IndicatorCalculationResult:
        ind = self.spec.indicators[indicator_id]
        elig = validate_input_eligibility(indicator_id, self.spec)
        if not elig.eligible:
            return IndicatorCalculationResult(
                indicator_id=indicator_id,
                name=ind.name,
                domain_id=ind.domain_id,
                available=False,
                unit=ind.unit,
                observation_period="N/A",
                source_dataset_id=ind.source_dataset_id,
                geographic_resolution="N/A",
                base_weight=ind.weight,
                effective_weight=0.0,
                validation_status="unavailable",
                missingness_status="NOT_APPLICABLE",
                confidence_tier=bundle.coordinate_confidence.lower(),
                limitations=[elig.reason or "Ineligible indicator."],
            )

        station_idx = 1 if (indicator_id == "IND-AQI-01" and scenario.station_mode == "second_nearest" and len(bundle.aqi_stations) > 1) else 0
        temp = validate_temporal_coverage(indicator_id, bundle, self.spec, station_index=station_idx)
        geo = validate_geographic_eligibility(indicator_id, bundle, self.spec, station_index=station_idx)

        combined_lims = list(dict.fromkeys(temp.limitations + geo.limitations))

        if not temp.passed or not geo.passed:
            miss = temp.missingness_status if not temp.passed else geo.missingness_status
            return IndicatorCalculationResult(
                indicator_id=indicator_id,
                name=ind.name,
                domain_id=ind.domain_id,
                available=False,
                unit=ind.unit,
                observation_period=temp.observation_period,
                source_dataset_id=ind.source_dataset_id,
                geographic_resolution=geo.geographic_resolution,
                base_weight=ind.weight,
                effective_weight=0.0,
                validation_status="suppressed",
                missingness_status=miss or "INSUFFICIENT_COVERAGE",
                confidence_tier=geo.confidence_tier,
                limitations=combined_lims,
            )

        if indicator_id == "IND-AQI-01":
            raw_val, norm_val, details = compute_aqi_indicator(bundle, self.spec, scenario, station_index=station_idx)
        elif indicator_id == "IND-GRN-01":
            raw_val, norm_val, details = compute_ndvi_indicator(bundle, self.spec, scenario)
        else:
            raw_val, norm_val, details = compute_accessibility_indicator(indicator_id, bundle, self.spec, scenario)

        if raw_val is None or norm_val is None:
            return IndicatorCalculationResult(
                indicator_id=indicator_id,
                name=ind.name,
                domain_id=ind.domain_id,
                available=False,
                unit=ind.unit,
                observation_period=temp.observation_period,
                source_dataset_id=ind.source_dataset_id,
                geographic_resolution=geo.geographic_resolution,
                base_weight=ind.weight,
                effective_weight=0.0,
                validation_status="suppressed",
                missingness_status="NO_OBSERVATIONS",
                confidence_tier=geo.confidence_tier,
                limitations=combined_lims + ["Transformation returned NULL; zero-imputation prohibited."],
            )

        val_status = (
            "valid_with_limitations"
            if (temp.is_stale_warning or geo.is_limited_coverage)
            else "valid"
        )
        return IndicatorCalculationResult(
            indicator_id=indicator_id,
            name=ind.name,
            domain_id=ind.domain_id,
            available=True,
            raw_measurement=round(raw_val, 6),
            unit=ind.unit,
            observation_period=temp.observation_period,
            source_dataset_id=ind.source_dataset_id,
            geographic_resolution=geo.geographic_resolution,
            normalized_value=round(norm_val, 6),
            base_weight=ind.weight,
            effective_weight=ind.weight,
            weighted_contribution=round(ind.weight * norm_val, 6),
            validation_status=val_status,
            confidence_tier=geo.confidence_tier,
            limitations=combined_lims,
            intermediate_details=details,
        )

    def score_bundle(self, bundle: LocalityInputBundle) -> LocalityScoreResult:
        """Deterministically evaluate a pre-fetched LocalityInputBundle across S0 and S1-S4."""
        scenarios = self.spec.scenarios
        s0_spec = next(s for s in scenarios if s.id == "S0")

        # 1. Central scenario S0
        s0_inds = [self._evaluate_indicator(ind_id, bundle, s0_spec) for ind_id in self.spec.indicators]
        s0_domains = apply_weights_and_aggregate_domains(s0_inds, self.spec, scenario=s0_spec)
        coverage = evaluate_coverage(s0_domains, self.spec)
        s0_domains = apply_domain_renormalization(s0_domains, coverage)

        central_exact = compute_overall_from_domains(s0_domains) if (
            coverage.mandatory_domains_passed
            and coverage.available_domain_count >= self.spec.missingness_and_coverage_policy["minimum_domain_coverage_count"]
            and coverage.available_indicator_count >= self.spec.missingness_and_coverage_policy["minimum_indicator_coverage_count"]
        ) else None

        # 2. Approved alternative scenarios S0..S4
        scenario_results: list[ScenarioScoreResult] = []
        valid_scenario_rounded: list[int] = []
        for sc in scenarios:
            if sc.id == "S0":
                sc_doms = s0_domains
                sc_exact = central_exact
            else:
                sc_inds = [self._evaluate_indicator(ind_id, bundle, sc) for ind_id in self.spec.indicators]
                sc_doms = apply_weights_and_aggregate_domains(sc_inds, self.spec, scenario=sc)
                sc_cov = evaluate_coverage(sc_doms, self.spec)
                sc_doms = apply_domain_renormalization(sc_doms, sc_cov)
                sc_exact = (
                    compute_overall_from_domains(sc_doms)
                    if (
                        sc_cov.mandatory_domains_passed
                        and sc_cov.available_domain_count >= self.spec.missingness_and_coverage_policy["minimum_domain_coverage_count"]
                        and sc_cov.available_indicator_count >= self.spec.missingness_and_coverage_policy["minimum_indicator_coverage_count"]
                    )
                    else None
                )
            sc_rounded = round(sc_exact) if sc_exact is not None else None
            if sc_rounded is not None:
                valid_scenario_rounded.append(sc_rounded)
            scenario_results.append(
                ScenarioScoreResult(
                    scenario_id=sc.id,
                    scenario_name=sc.name,
                    overall_score=round(sc_exact, 4) if sc_exact is not None else None,
                    rounded_score=sc_rounded,
                    domain_scores={d.domain_id: d.raw_score for d in sc_doms},
                )
            )

        sens_min = min(valid_scenario_rounded) if valid_scenario_rounded else None
        sens_max = max(valid_scenario_rounded) if valid_scenario_rounded else None
        spread = (sens_max - sens_min) if (sens_min is not None and sens_max is not None) else None

        suppression = evaluate_suppression(
            s0_domains,
            coverage,
            bundle.coordinate_confidence,
            spread,
            self.spec,
        )

        final_central_int = round(central_exact) if (central_exact is not None and not suppression.score_suppressed) else None
        final_central_exact = round(central_exact, 4) if (central_exact is not None and not suppression.score_suppressed) else None
        tier = assign_score_tier(final_central_int, self.spec)

        if suppression.score_suppressed:
            sens_min = None
            sens_max = None
            spread = None

        explanation = generate_explanation(
            locality_name=bundle.locality_name,
            central_score=final_central_int,
            sensitivity_min=sens_min,
            sensitivity_max=sens_max,
            score_tier=tier,
            domain_results=s0_domains,
            coverage=coverage,
            suppression=suppression,
            scenarios=scenario_results,
            excluded_notes=bundle.excluded_context_notes,
            spec=self.spec,
        )

        excluded_status = {
            k: {
                "domain_id": str(v.get("domain_id", "")),
                "eligibility": str(v.get("eligibility", "")),
                "missingness_state": str(v.get("missingness_state", "")),
                "note": bundle.excluded_context_notes.get(str(v.get("domain_id", "")), ""),
            }
            for k, v in self.spec.excluded_and_contextual_indicators.items()
        }

        return LocalityScoreResult(
            locality_code=bundle.locality_code,
            locality_name=bundle.locality_name,
            coordinate_confidence=bundle.coordinate_confidence.lower(),
            geographic_reference={
                "latitude": bundle.latitude,
                "longitude": bundle.longitude,
                "reference_point_type": bundle.reference_point_type,
                "boundary_availability_status": bundle.boundary_availability_status,
                "coordinate_source": bundle.coordinate_source,
            },
            methodology_version=self.spec.methodology_version,
            weight_label=self.spec.weight_label,
            display_label=self.spec.assessments["current_quality"]["display_label"],
            score_as_of_date=bundle.score_as_of_date,
            calculated_at=datetime.now(timezone.utc),
            publication_state=suppression.publication_state,
            central_score=final_central_int,
            central_score_exact=final_central_exact,
            sensitivity_min=sens_min,
            sensitivity_max=sens_max,
            sensitivity_spread=spread,
            sensitivity_range_label=self.spec.sensitivity_scenarios["range_label"],
            score_tier=tier,
            band_only=suppression.band_only,
            coverage=coverage,
            suppression=suppression,
            domains=s0_domains,
            scenarios=scenario_results,
            explanation=explanation,
            excluded_domains_status=excluded_status,
        )

    def evaluate_locality(
        self,
        session: Session,
        locality_code: str,
        score_as_of_date: date | None = None,
    ) -> LocalityScoreResult | None:
        loc = ScoringInputRetriever.fetch_locality_by_code(session, locality_code)
        if loc is None:
            return None
        as_of = score_as_of_date or self.spec.score_as_of_date
        bundle = ScoringInputRetriever.build_bundle(session, loc, as_of)
        return self.score_bundle(bundle)

    def evaluate_all_localities(
        self,
        session: Session,
        score_as_of_date: date | None = None,
    ) -> list[LocalityScoreResult]:
        as_of = score_as_of_date or self.spec.score_as_of_date
        localities = ScoringInputRetriever.fetch_all_localities(session)
        results: list[LocalityScoreResult] = []
        for loc in localities:
            bundle = ScoringInputRetriever.build_bundle(session, loc, as_of)
            results.append(self.score_bundle(bundle))
        return results

    def persist_snapshot(self, session: Session, result: LocalityScoreResult) -> ScoreSnapshot:
        """Persist versioned snapshot to score_snapshots & score_components (never alters other versions)."""
        loc = session.execute(
            select(Locality).where(Locality.locality_code == result.locality_code)
        ).scalar_one()

        existing = session.execute(
            select(ScoreSnapshot).where(
                ScoreSnapshot.locality_id == loc.id,
                ScoreSnapshot.score_domain == "current_quality",
                ScoreSnapshot.methodology_version == result.methodology_version,
                ScoreSnapshot.scoring_date == result.score_as_of_date,
            )
        ).scalar_one_or_none()
        if existing is not None:
            session.execute(delete(ScoreComponent).where(ScoreComponent.snapshot_id == existing.id))
            session.delete(existing)
            session.flush()

        snap = ScoreSnapshot(
            locality_id=loc.id,
            score_domain="current_quality",
            methodology_version=result.methodology_version,
            scoring_date=result.score_as_of_date,
            overall_score=float(result.central_score) if result.central_score is not None else None,
            sensitivity_min=float(result.sensitivity_min) if result.sensitivity_min is not None else None,
            sensitivity_max=float(result.sensitivity_max) if result.sensitivity_max is not None else None,
            score_tier=result.score_tier,
            publication_state=result.publication_state,
            calculated_at=result.calculated_at,
            coverage_pct=result.coverage.domain_coverage_pct,
            confidence_tier=result.coordinate_confidence,
            notes=(
                f"{result.publication_state} | tier={result.score_tier} | "
                f"range=[{result.sensitivity_min}-{result.sensitivity_max}] | {result.weight_label}"
            ),
            input_references={
                "indicators": [
                    {
                        "indicator_id": i.indicator_id,
                        "source_dataset_id": i.source_dataset_id,
                        "observation_period": i.observation_period,
                        "geographic_resolution": i.geographic_resolution,
                    }
                    for d in result.domains
                    for i in d.indicators
                ]
            },
            domain_contributions=[
                {
                    "domain_id": d.domain_id,
                    "domain_name": d.domain_name,
                    "available": d.available,
                    "raw_score": d.raw_score,
                    "rounded_score": d.rounded_score,
                    "base_weight": d.base_weight,
                    "effective_weight": d.effective_weight,
                    "weighted_contribution": d.weighted_contribution,
                    "validation_status": d.validation_status,
                }
                for d in result.domains
            ],
            sensitivity_scenarios={
                "range_label": result.sensitivity_range_label,
                "sensitivity_spread": result.sensitivity_spread,
                "scenarios": [s.model_dump(mode="json") for s in result.scenarios],
            },
            coverage_details=result.coverage.model_dump(mode="json"),
            limitations=result.suppression.limitations,
            methodology_metadata={
                "methodology_version": result.methodology_version,
                "weight_label": result.weight_label,
                "display_label": result.display_label,
                "excluded_domains_status": result.excluded_domains_status,
            },
        )
        session.add(snap)
        session.flush()

        for dom in result.domains:
            for ind in dom.indicators:
                if ind.available:
                    miss_state = "available"
                elif ind.missingness_status == "INSUFFICIENT_COVERAGE":
                    miss_state = "partial"
                else:
                    miss_state = "unavailable"
                session.add(
                    ScoreComponent(
                        snapshot_id=snap.id,
                        indicator_code=ind.indicator_id,
                        indicator_name=ind.name,
                        raw_value=ind.raw_measurement,
                        normalized_value=(ind.normalized_value / 100.0) if ind.normalized_value is not None else None,
                        weight=ind.effective_weight,
                        confidence_tier=ind.confidence_tier,
                        coverage_pct=100.0 if ind.available else 0.0,
                        missingness_status=miss_state,
                        evidence_metadata={
                            "domain_id": ind.domain_id,
                            "unit": ind.unit,
                            "observation_period": ind.observation_period,
                            "source_dataset_id": ind.source_dataset_id,
                            "geographic_resolution": ind.geographic_resolution,
                            "normalized_0_100": ind.normalized_value,
                            "weighted_contribution": ind.weighted_contribution,
                            "validation_status": ind.validation_status,
                            "missingness_category": ind.missingness_status,
                            "limitations": ind.limitations,
                            "intermediate_details": ind.intermediate_details,
                        },
                    )
                )
        for exc_id, exc_meta in result.excluded_domains_status.items():
            session.add(
                ScoreComponent(
                    snapshot_id=snap.id,
                    indicator_code=exc_id,
                    indicator_name=exc_meta["domain_id"],
                    raw_value=None,
                    normalized_value=None,
                    weight=0.0,
                    confidence_tier="unknown",
                    coverage_pct=0.0,
                    missingness_status="macro_context_only"
                    if exc_meta["eligibility"] == "Contextual only"
                    else "unavailable",
                    evidence_metadata=exc_meta,
                )
            )
        session.flush()
        return snap

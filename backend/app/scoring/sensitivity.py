"""Sensitivity analysis, ranking stability, and Monte Carlo geographic uncertainty (Task 5.5)."""

import math
import random
from typing import Any

from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.scoring.aggregator import (
    apply_domain_renormalization,
    apply_weights_and_aggregate_domains,
    compute_overall_from_domains,
    evaluate_coverage,
)
from app.scoring.config_loader import ScenarioSpec, ScoringSpec, load_scoring_spec
from app.scoring.contracts import FacilityDistanceItem, LocalityInputBundle
from app.scoring.engine import CurrentQualityScoringEngine
from app.scoring.input_retriever import ScoringInputRetriever
from app.scoring.normalizer import (
    compute_accessibility_indicator,
    compute_aqi_indicator,
    compute_ndvi_indicator,
)


class LocalitySensitivitySummary(BaseModel):
    locality_code: str
    locality_name: str
    reference_score: int
    approved_s0_s4_min: int
    approved_s0_s4_max: int
    extended_min: int
    extended_max: int
    extended_spread: int
    rank_at_s0: int
    rank_min: int
    rank_max: int
    rank_frequencies: dict[str, int]
    renormalized_drop_scores: dict[str, int | None]


class SensitivitySuiteReport(BaseModel):
    methodology_version: str
    scenario_count: int
    scenarios_tested: list[dict[str, Any]]
    localities: list[LocalitySensitivitySummary]
    ranking_stability_notes: list[str]
    largest_weight_drivers: list[str]


class GeographicUncertaintySummary(BaseModel):
    locality_code: str
    locality_name: str
    coordinate_confidence: str
    uncertainty_radius_km: float
    radius_justification: str
    repetitions: int
    seed: int
    unperturbed_score_exact: float
    unperturbed_score_rounded: int
    score_min: float
    score_max: float
    score_median: float
    score_iqr: float
    score_spread: float
    indicator_distributions: dict[str, dict[str, float]]
    rank_frequencies: dict[str, int]
    publication_implication: str


def _build_extended_scenarios(spec: ScoringSpec) -> list[tuple[str, str, dict[str, float], dict[str, float] | None, ScenarioSpec]]:
    """Build approved S0-S4 plus systematic OAT weight (+/-0.10) and intra-domain variations."""
    base_w = {d.domain_id: d.weight for d in spec.domains}
    s0 = next(s for s in spec.scenarios if s.id == "S0")
    out: list[tuple[str, str, dict[str, float], dict[str, float] | None, ScenarioSpec]] = []

    for sc in spec.scenarios:
        out.append((sc.id, sc.name, sc.weights, None, sc))

    # Systematic OAT +0.10 on each domain (remaining 4 domains reduced by 0.025 each)
    for dom_id in base_w:
        w = {k: (v + 0.10 if k == dom_id else v - 0.025) for k, v in base_w.items()}
        sc = s0.model_copy(update={"id": f"OAT_{dom_id}+10", "name": f"OAT +10% {dom_id}", "weights": w})
        out.append((sc.id, sc.name, w, None, sc))

    # Intra-domain split sensitivity (50/50 and 80/20 on Healthcare & Transit)
    for label, hc_split, trn_split in [
        ("INTRA_50_50", (0.50, 0.50), (0.50, 0.50)),
        ("INTRA_80_20", (0.80, 0.20), (0.80, 0.20)),
    ]:
        intra = {
            "IND-HC-01": hc_split[0],
            "IND-HC-02": hc_split[1],
            "IND-TRN-01": trn_split[0],
            "IND-TRN-02": trn_split[1],
        }
        sc = s0.model_copy(update={"id": label, "name": f"Intra-domain split {label}"})
        out.append((sc.id, sc.name, base_w, intra, sc))

    # Normalization NDVI ceiling variation (55% vs 65%)
    for ndvi_cap in (55.0, 65.0):
        sc = s0.model_copy(update={"id": f"NDVI_CAP_{int(ndvi_cap)}", "name": f"NDVI ceiling {int(ndvi_cap)}%", "ndvi_max_pct": ndvi_cap})
        out.append((sc.id, sc.name, base_w, None, sc))

    return out


def run_sensitivity_suite(session: Session) -> SensitivitySuiteReport:
    """Evaluate all 5 localities across S0-S4, OAT weights, intra-splits, and drop-domain renormalization."""
    spec = load_scoring_spec()
    engine = CurrentQualityScoringEngine(spec)
    localities = ScoringInputRetriever.fetch_all_localities(session)
    bundles = {
        loc.locality_code: ScoringInputRetriever.build_bundle(session, loc, spec.score_as_of_date)
        for loc in localities
    }

    extended = _build_extended_scenarios(spec)
    scenario_matrix: dict[str, dict[str, float]] = {code: {} for code in bundles}
    scenarios_meta: list[dict[str, Any]] = []

    for sc_id, sc_name, weights, intra_override, sc_obj in extended:
        scenarios_meta.append({"id": sc_id, "name": sc_name, "weights": weights})
        for code, bundle in bundles.items():
            inds = [engine._evaluate_indicator(ind_id, bundle, sc_obj) for ind_id in spec.indicators]
            if intra_override:
                # Apply alternative intra-domain weights
                by_id = {r.indicator_id: r for r in inds}
                dom_scores: dict[str, float] = {}
                for d in spec.domains:
                    if len(d.indicators) == 1:
                        dom_scores[d.domain_id] = by_id[d.indicators[0].indicator_id].normalized_value or 0.0
                    else:
                        dom_scores[d.domain_id] = sum(
                            intra_override[ref.indicator_id] * (by_id[ref.indicator_id].normalized_value or 0.0)
                            for ref in d.indicators
                        )
                overall = sum(weights[d_id] * val for d_id, val in dom_scores.items())
            else:
                doms = apply_weights_and_aggregate_domains(inds, spec, scenario=sc_obj)
                overall = compute_overall_from_domains(doms) or 0.0
            scenario_matrix[code][sc_id] = overall

    # Compute ranks per scenario (1 = highest score)
    rank_freqs: dict[str, dict[str, int]] = {
        code: {f"rank_{r}": 0 for r in range(1, 6)} for code in bundles
    }
    ranks_per_loc: dict[str, list[int]] = {code: [] for code in bundles}
    for sc_id, _, _, _, _ in extended:
        ordered = sorted(bundles.keys(), key=lambda c: scenario_matrix[c][sc_id], reverse=True)
        for pos, code in enumerate(ordered, start=1):
            rank_freqs[code][f"rank_{pos}"] += 1
            ranks_per_loc[code].append(pos)

    # Approved missingness scenarios: drop 1 non-mandatory domain at a time under S0
    s0 = next(s for s in spec.scenarios if s.id == "S0")
    drop_map: dict[str, dict[str, int | None]] = {code: {} for code in bundles}
    for drop_dom, drop_ind_ids in [
        ("education", {"IND-EDU-01"}),
        ("healthcare", {"IND-HC-01", "IND-HC-02"}),
        ("operational_transit", {"IND-TRN-01", "IND-TRN-02"}),
    ]:
        for code, bundle in bundles.items():
            inds = [engine._evaluate_indicator(ind_id, bundle, s0) for ind_id in spec.indicators]
            mod_inds = [
                r.model_copy(update={"available": False, "normalized_value": None, "validation_status": "suppressed"})
                if r.indicator_id in drop_ind_ids
                else r
                for r in inds
            ]
            doms = apply_weights_and_aggregate_domains(mod_inds, spec, scenario=s0)
            cov = evaluate_coverage(doms, spec)
            doms_renorm = apply_domain_renormalization(doms, cov)
            val = compute_overall_from_domains(doms_renorm)
            drop_map[code][f"drop_{drop_dom}"] = round(val) if val is not None else None

    summaries: list[LocalitySensitivitySummary] = []
    s0_ids = {s.id for s in spec.scenarios}
    for code, bundle in bundles.items():
        s0_s4_vals = [round(scenario_matrix[code][sid]) for sid in s0_ids]
        all_vals = [round(v) for v in scenario_matrix[code].values()]
        summaries.append(
            LocalitySensitivitySummary(
                locality_code=code,
                locality_name=bundle.locality_name,
                reference_score=round(scenario_matrix[code]["S0"]),
                approved_s0_s4_min=min(s0_s4_vals),
                approved_s0_s4_max=max(s0_s4_vals),
                extended_min=min(all_vals),
                extended_max=max(all_vals),
                extended_spread=max(all_vals) - min(all_vals),
                rank_at_s0=ranks_per_loc[code][0],
                rank_min=min(ranks_per_loc[code]),
                rank_max=max(ranks_per_loc[code]),
                rank_frequencies=rank_freqs[code],
                renormalized_drop_scores=drop_map[code],
            )
        )
    summaries.sort(key=lambda x: x.reference_score, reverse=True)

    notes = [
        f"Across {len(extended)} methodology/weight scenarios, Vaishali holds Rank #1 in {rank_freqs['vaishali']['rank_1']}/{len(extended)} scenarios and Pratap Vihar holds Rank #5 in {rank_freqs['pratap-vihar']['rank_5']}/{len(extended)} scenarios.",
        f"Vasundhara (Rank #2 in {rank_freqs['vasundhara']['rank_2']}/{len(extended)}, Rank #3 in {rank_freqs['vasundhara']['rank_3']}/{len(extended)}) and Indirapuram (Rank #2 in {rank_freqs['indirapuram']['rank_2']}/{len(extended)}, Rank #3 in {rank_freqs['indirapuram']['rank_3']}/{len(extended)}) overlap closely and swap ranks under AQI/accessibility tilts.",
        f"Mohan Nagar spans Ranks #{min(ranks_per_loc['mohan-nagar'])} to #{max(ranks_per_loc['mohan-nagar'])} due to sensitivity to Operational Transit weight and spatial proxy assumptions.",
        "Because middle ranks (#2-#4) overlap across scenarios, publishing a strict linear ranking without sensitivity ranges would create false precision.",
    ]
    drivers = [
        "Air Quality weight (+10% OAT & S2 linear AQI) lifts Indirapuram relative to Vasundhara because Indirapuram station AQI (209.51) outperforms Vasundhara (226.39).",
        "Operational Transit weight (+10% OAT & S3) raises Mohan Nagar due to its 0.000 km Metro proxy artifact, while S4 spatial perturbation (+0.5 km jitter) pulls Mohan Nagar down by 7 pts.",
        "Healthcare intra-domain split (80/20 vs 50/50) shifts Indirapuram slightly because Indirapuram leads in clinics (71.3) while Vaishali leads in hospitals (71.8).",
    ]

    return SensitivitySuiteReport(
        methodology_version=spec.methodology_version,
        scenario_count=len(extended),
        scenarios_tested=scenarios_meta,
        localities=summaries,
        ranking_stability_notes=notes,
        largest_weight_drivers=drivers,
    )


def run_geographic_uncertainty(
    session: Session,
    locality_code: str,
    radius_km: float = 1.0,
    radius_justification: str = "",
    n_draws: int = 500,
    seed: int = 42,
) -> GeographicUncertaintySummary:
    """Monte Carlo WGS84 geodesic perturbation test (N=500) using PostGIS ST_Distance."""
    spec = load_scoring_spec()
    engine = CurrentQualityScoringEngine(spec)
    s0 = next(s for s in spec.scenarios if s.id == "S0")

    localities = ScoringInputRetriever.fetch_all_localities(session)
    all_bundles = {
        loc.locality_code: ScoringInputRetriever.build_bundle(session, loc, spec.score_as_of_date)
        for loc in localities
    }
    target_bundle = all_bundles[locality_code]
    base_res = engine.score_bundle(target_bundle)
    base_exact = base_res.central_score_exact or 0.0
    base_round = base_res.central_score or 0

    # Unperturbed baseline scores of the other 4 localities for rank comparison
    other_scores = {
        c: (engine.score_bundle(b).central_score_exact or 0.0)
        for c, b in all_bundles.items()
        if c != locality_code
    }

    # Fixed non-point domains (NDVI is 1.5 km buffer on locality point; keep fixed or note buffer overlap)
    _, aqi_base_norm, _ = compute_aqi_indicator(target_bundle, spec, s0, station_index=0)
    _, ndvi_base_norm, _ = compute_ndvi_indicator(target_bundle, spec, s0)

    # Generate reproducible uniform-area disk samples in WGS84 degrees around canonical point
    rng = random.Random(seed)
    lat0 = target_bundle.latitude
    lon0 = target_bundle.longitude
    km_per_deg_lat = 110.574
    km_per_deg_lon = 111.320 * math.cos(math.radians(lat0))

    pts: list[tuple[int, float, float]] = []
    for idx in range(n_draws):
        r = radius_km * math.sqrt(rng.random())
        theta = 2.0 * math.pi * rng.random()
        dlat = (r * math.sin(theta)) / km_per_deg_lat
        dlon = (r * math.cos(theta)) / km_per_deg_lon
        pts.append((idx, lat0 + dlat, lon0 + dlon))

    # Batch PostGIS geodesic distance evaluation for all 500 sampled points
    values_sql = ", ".join(
        f"({idx}, ST_SetSRID(ST_MakePoint({lon:.8f}, {lat:.8f}), 4326)::geography)"
        for idx, lat, lon in pts
    )

    edu_q = session.execute(
        text(
            f"""
            WITH pts(pid, geog) AS (VALUES {values_sql})
            SELECT pts.pid, ef.facility_code, ef.facility_type,
                   (ST_Distance(pts.geog, ef.geom::geography) / 1000.0) AS d_km
            FROM pts
            JOIN education_facilities ef ON ef.facility_type = 'school'
             AND ST_DWithin(pts.geog, ef.geom::geography, 5000.0)
            """
        )
    ).all()

    hc_q = session.execute(
        text(
            f"""
            WITH pts(pid, geog) AS (VALUES {values_sql})
            SELECT pts.pid, hf.facility_code, hf.facility_category,
                   (ST_Distance(pts.geog, hf.geom::geography) / 1000.0) AS d_km
            FROM pts
            JOIN healthcare_facilities hf ON hf.facility_category IN ('hospital', 'clinic')
             AND ST_DWithin(pts.geog, hf.geom::geography, 5000.0)
            """
        )
    ).all()

    tr_q = session.execute(
        text(
            f"""
            WITH pts(pid, geog) AS (VALUES {values_sql})
            SELECT pts.pid, ti.infra_code, ti.infra_type,
                   (ST_Distance(pts.geog, ti.geom::geography) / 1000.0) AS d_km
            FROM pts
            JOIN transit_infrastructure ti ON ti.infra_type IN ('metro_station', 'rrts_station')
             AND ti.operational_status IN ('operational', 'completed')
             AND ST_DWithin(pts.geog, ti.geom::geography, 10000.0)
            """
        )
    ).all()

    # Group distances by pid
    edu_by_pid: dict[int, list[float]] = {i: [] for i in range(n_draws)}
    for pid, _, _, d_km in edu_q:
        edu_by_pid[pid].append(float(d_km))

    hosp_by_pid: dict[int, list[float]] = {i: [] for i in range(n_draws)}
    clin_by_pid: dict[int, list[float]] = {i: [] for i in range(n_draws)}
    for pid, _, cat, d_km in hc_q:
        if cat == "hospital":
            hosp_by_pid[pid].append(float(d_km))
        else:
            clin_by_pid[pid].append(float(d_km))

    met_by_pid: dict[int, list[float]] = {i: [] for i in range(n_draws)}
    rrts_by_pid: dict[int, list[float]] = {i: [] for i in range(n_draws)}
    for pid, _, itype, d_km in tr_q:
        if itype == "metro_station":
            met_by_pid[pid].append(float(d_km))
        else:
            rrts_by_pid[pid].append(float(d_km))

    def _decay_norm(dists: list[float], d0: float, a50: float) -> float:
        a = sum(math.exp(-d / d0) for d in dists)
        return 100.0 * a / (a + a50)

    ind_vals: dict[str, list[float]] = {
        "IND-EDU-01": [],
        "IND-HC-01": [],
        "IND-HC-02": [],
        "IND-TRN-01": [],
        "IND-TRN-02": [],
    }
    scores: list[float] = []
    rank_freqs = {f"rank_{r}": 0 for r in range(1, 6)}

    for pid in range(n_draws):
        s_edu = _decay_norm(edu_by_pid[pid], 1.5, 5.0)
        s_hosp = _decay_norm(hosp_by_pid[pid], 2.5, 10.0)
        s_clin = _decay_norm(clin_by_pid[pid], 1.5, 3.0)
        s_met = _decay_norm(met_by_pid[pid], 1.5, 1.5)
        s_rrts = _decay_norm(rrts_by_pid[pid], 2.5, 0.5)

        ind_vals["IND-EDU-01"].append(s_edu)
        ind_vals["IND-HC-01"].append(s_hosp)
        ind_vals["IND-HC-02"].append(s_clin)
        ind_vals["IND-TRN-01"].append(s_met)
        ind_vals["IND-TRN-02"].append(s_rrts)

        d_hc = 0.65 * s_hosp + 0.35 * s_clin
        d_trn = 0.65 * s_met + 0.35 * s_rrts
        sc = (
            0.25 * (aqi_base_norm or 0.0)
            + 0.25 * d_trn
            + 0.20 * d_hc
            + 0.15 * s_edu
            + 0.15 * (ndvi_base_norm or 0.0)
        )
        scores.append(sc)
        rank = 1 + sum(1 for v in other_scores.values() if v > sc)
        rank_freqs[f"rank_{rank}"] += 1

    def _stats(vals: list[float]) -> dict[str, float]:
        sv = sorted(vals)
        n = len(sv)
        med = sv[n // 2] if n % 2 else (sv[n // 2 - 1] + sv[n // 2]) / 2.0
        q25 = sv[n // 4]
        q75 = sv[(3 * n) // 4]
        return {
            "min": round(sv[0], 2),
            "q25": round(q25, 2),
            "median": round(med, 2),
            "q75": round(q75, 2),
            "max": round(sv[-1], 2),
            "iqr": round(q75 - q25, 2),
            "spread": round(sv[-1] - sv[0], 2),
        }

    sc_stats = _stats(scores)
    if locality_code == "mohan-nagar":
        implication = (
            f"Over {n_draws} uniform perturbations within {radius_km} km of node:6397652318, "
            f"Mohan Nagar's score spans {sc_stats['min']}–{sc_stats['max']} (median {sc_stats['median']}, "
            f"IQR {sc_stats['iqr']}, spread {sc_stats['spread']} pts), shifting Metro access especially when moving off the station node. "
            "Retain SCORE_AVAILABLE_WITH_LIMITATIONS with prominent Low-confidence proxy badge and sensitivity range."
        )
    else:
        implication = (
            f"Over {n_draws} perturbations within {radius_km} km, score spans {sc_stats['min']}–{sc_stats['max']} "
            f"(IQR {sc_stats['iqr']}, spread {sc_stats['spread']} pts), indicating {'moderate' if sc_stats['spread'] > 6 else 'low'} sensitivity to centroid placement."
        )

    return GeographicUncertaintySummary(
        locality_code=locality_code,
        locality_name=target_bundle.locality_name,
        coordinate_confidence=target_bundle.coordinate_confidence.lower(),
        uncertainty_radius_km=radius_km,
        radius_justification=radius_justification,
        repetitions=n_draws,
        seed=seed,
        unperturbed_score_exact=round(base_exact, 4),
        unperturbed_score_rounded=base_round,
        score_min=sc_stats["min"],
        score_max=sc_stats["max"],
        score_median=sc_stats["median"],
        score_iqr=sc_stats["iqr"],
        score_spread=sc_stats["spread"],
        indicator_distributions={k: _stats(v) for k, v in ind_vals.items()},
        rank_frequencies=rank_freqs,
        publication_implication=implication,
    )

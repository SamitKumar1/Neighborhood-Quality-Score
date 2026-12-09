"""Config-driven indicator transformation and [0, 100] normalization module."""

import math
from datetime import date
from typing import Any

from app.scoring.config_loader import IndicatorSpec, ScenarioSpec, ScoringSpec
from app.scoring.contracts import LocalityInputBundle
from app.scoring.validators import _season_for_month, select_ndvi_record


def compute_cpcb_subindex(
    pollutant_code: str,
    value: float,
    breakpoints: dict[str, list[list[float]]],
    severe_cap: float = 500.0,
) -> float:
    """Compute continuous CPCB sub-index for a single pollutant concentration."""
    bps = breakpoints[pollutant_code]
    for blo, bhi, ilo, ihi in bps[:-1]:
        if value <= bhi:
            return ilo + ((ihi - ilo) / (bhi - blo)) * (value - blo)
    blo, bhi, ilo, ihi = bps[-1]
    raw = ilo + ((ihi - ilo) / (bhi - blo)) * (value - blo)
    return min(severe_cap, raw)


def normalize_aqi_score(
    annual_aqi: float,
    ind: IndicatorSpec,
    mode: str = "cpcb_naqi_piecewise_inverted",
) -> float:
    """Map annual equal-season AQI (0-500) onto [0, 100] without 5-locality min-max."""
    severe_cap = float(ind.normalization.get("severe_cap", 500.0))
    clipped = max(0.0, min(severe_cap, annual_aqi))

    if mode == "linear_500":
        return 100.0 * (1.0 - clipped / severe_cap)

    pts = ind.normalization["score_breakpoints"]
    for p0, p1 in zip(pts[:-1], pts[1:]):
        x0, y0 = float(p0["aqi"]), float(p0["score"])
        x1, y1 = float(p1["aqi"]), float(p1["score"])
        if clipped <= x1:
            return y0 + ((y1 - y0) / (x1 - x0)) * (clipped - x0)
    return 0.0


def compute_aqi_indicator(
    bundle: LocalityInputBundle,
    spec: ScoringSpec,
    scenario: ScenarioSpec,
    station_index: int = 0,
) -> tuple[float | None, float | None, dict[str, Any]]:
    """Compute equal-season 4-season AQI and normalized [0, 100] score."""
    ind = spec.indicators["IND-AQI-01"]
    rules = ind.temporal_rules
    win_start = date.fromisoformat(rules["window_start"])
    win_end = min(date.fromisoformat(rules["window_end"]), bundle.score_as_of_date)
    seasons_cfg: dict[str, list[int]] = rules["seasons"]
    min_pol = int(rules["min_pollutants_per_day"])
    allowed_pols = set(ind.included_pollutants)
    req_period = ind.averaging_period or "24H"
    breakpoints = ind.normalization["pollutant_breakpoints"]
    severe_cap = float(ind.normalization.get("severe_cap", 500.0))

    stn = bundle.aqi_stations[station_index]
    by_date: dict[date, dict[str, float]] = {}
    for row in stn.observations:
        if row.observed_date < win_start or row.observed_date > win_end:
            continue
        if row.averaging_period != req_period or row.pollutant_code not in allowed_pols:
            continue
        if row.value is None or row.value < 0:
            continue
        by_date.setdefault(row.observed_date, {})[row.pollutant_code] = row.value

    seasonal_aqis: dict[str, list[float]] = {k: [] for k in seasons_cfg}
    prominent_counts: dict[str, int] = {}
    severe_pm25_days = 0
    total_eligible_days = 0

    for obs_d, pol_vals in by_date.items():
        has_pm = ("PM2.5" in pol_vals) or ("PM10" in pol_vals)
        if len(pol_vals) < min_pol or not has_pm:
            continue
        total_eligible_days += 1
        if pol_vals.get("PM2.5", 0.0) > 250.0:
            severe_pm25_days += 1

        subindices = {
            p: compute_cpcb_subindex(p, v, breakpoints, severe_cap=severe_cap)
            for p, v in pol_vals.items()
        }
        prominent_pol = max(subindices, key=lambda p: subindices[p])
        prominent_counts[prominent_pol] = prominent_counts.get(prominent_pol, 0) + 1
        daily_aqi = subindices[prominent_pol]
        s_name = _season_for_month(obs_d.month, seasons_cfg)
        seasonal_aqis[s_name].append(daily_aqi)

    seasonal_means = {
        s_name: (sum(vals) / len(vals) if vals else None)
        for s_name, vals in seasonal_aqis.items()
    }
    if any(v is None for v in seasonal_means.values()):
        return None, None, {"seasonal_means": seasonal_means}

    equal_season_aqi = sum(v for v in seasonal_means.values() if v is not None) / len(seasonal_means)
    norm_val = normalize_aqi_score(equal_season_aqi, ind, mode=scenario.aqi_normalization)

    seasonal_pct_gt_300 = {
        s_name: round(sum(1 for v in vals if v > 300.0) / len(vals) * 100.0, 2) if vals else None
        for s_name, vals in seasonal_aqis.items()
    }

    details = {
        "station_code": stn.station_code,
        "station_name": stn.location_name or stn.official_name,
        "station_distance_km": round(stn.distance_km, 4),
        "eligible_days": total_eligible_days,
        "equal_season_aqi": round(equal_season_aqi, 4),
        "seasonal_mean_aqi": {k: round(v, 2) if v is not None else None for k, v in seasonal_means.items()},
        "seasonal_pct_gt_300": seasonal_pct_gt_300,
        "severe_pm25_exceedance_days": severe_pm25_days,
        "prominent_pollutant_days": prominent_counts,
    }
    return equal_season_aqi, norm_val, details


def compute_ndvi_indicator(
    bundle: LocalityInputBundle,
    spec: ScoringSpec,
    scenario: ScenarioSpec,
) -> tuple[float | None, float | None, dict[str, Any]]:
    """Normalize Sentinel-2 vegetated cover percentage (NDVI > 0.20) to [0, 100]."""
    ind = spec.indicators["IND-GRN-01"]
    rec = select_ndvi_record(bundle, ind)
    if rec is None or rec.veg_pct_gt_0_20 is None:
        return None, None, {}

    raw_pct = rec.veg_pct_gt_0_20
    min_pct = float(ind.normalization.get("min_pct", 0.0))
    max_pct = float(scenario.ndvi_max_pct or ind.normalization.get("max_pct", 60.0))
    norm_val = max(0.0, min(100.0, ((raw_pct - min_pct) / (max_pct - min_pct)) * 100.0))

    details = {
        "scene_id": rec.scene_id,
        "acquisition_date": rec.acquisition_date.isoformat(),
        "processing_baseline": rec.processing_baseline,
        "cloud_pct": rec.cloud_pct,
        "veg_pct_gt_0_20": raw_pct,
        "mean_ndvi": rec.mean_ndvi,
        "dense_veg_pct_gt_0_30": rec.dense_veg_pct_gt_0_30,
        "max_pct_anchor": max_pct,
    }
    return raw_pct, norm_val, details


def compute_accessibility_indicator(
    indicator_id: str,
    bundle: LocalityInputBundle,
    spec: ScoringSpec,
    scenario: ScenarioSpec,
) -> tuple[float | None, float | None, dict[str, Any]]:
    """Compute exponential distance-decay A(x) and hyperbolic half-saturation [0, 100]."""
    ind = spec.indicators[indicator_id]
    norm_cfg = ind.normalization
    d0 = float(norm_cfg["d0_km"]) * float(scenario.decay_scale)
    r_max = float(norm_cfg["r_max_km"])
    w = float(norm_cfg.get("weight_w", 1.0))
    a50 = float(norm_cfg["A50"])
    jitter = float(scenario.low_coord_distance_jitter_km) if bundle.coordinate_confidence.lower() == "low" else 0.0

    filt = ind.facility_filter
    if ind.target_entity_type == "education_facility":
        pool = [f for f in bundle.education_distances if f.category == filt.get("facility_type")]
    elif ind.target_entity_type == "healthcare_facility":
        pool = [f for f in bundle.healthcare_distances if f.category == filt.get("facility_category")]
    elif ind.target_entity_type == "transit_infrastructure":
        allowed_status = set(filt.get("operational_status", ["operational", "completed"]))
        pool = [
            f
            for f in bundle.transit_distances
            if f.category == filt.get("infra_type") and (f.operational_status in allowed_status)
        ]
    else:
        pool = []

    within_radius = [f for f in pool if f.distance_km <= r_max]
    contributions: list[float] = []
    for item in within_radius:
        d_eff = max(0.0, item.distance_km + jitter)
        contributions.append(w * math.exp(-d_eff / d0))

    raw_decay = sum(contributions)
    norm_val = (100.0 * raw_decay / (raw_decay + a50)) if (raw_decay + a50) > 0 else 0.0
    nearest_km = min((f.distance_km for f in within_radius), default=None)

    details = {
        "facility_count_within_r_max": len(within_radius),
        "r_max_km": r_max,
        "d0_km_effective": round(d0, 4),
        "a50": a50,
        "nearest_distance_km": round(nearest_km, 4) if nearest_km is not None else None,
        "raw_decay_A": round(raw_decay, 6),
        "jitter_km_applied": jitter,
    }
    return raw_decay, norm_val, details

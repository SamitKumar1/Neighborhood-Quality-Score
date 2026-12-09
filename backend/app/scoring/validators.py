"""Separated eligibility, temporal, and geographic validation stages for V0.1 scoring."""

from datetime import date

from app.scoring.config_loader import IndicatorSpec, ScoringSpec
from app.scoring.contracts import (
    EligibilityCheckResult,
    GeographicValidationResult,
    LocalityInputBundle,
    NdviInputRecord,
    TemporalValidationResult,
)

_ELIGIBLE_CLASSES = {"Eligible for V1 scoring", "Eligible with documented limitations"}


def validate_input_eligibility(
    indicator_id: str,
    spec: ScoringSpec,
) -> EligibilityCheckResult:
    """Validate whether an indicator ID is eligible under the frozen V0.1 configuration."""
    if indicator_id in spec.indicators:
        ind = spec.indicators[indicator_id]
        if ind.eligibility in _ELIGIBLE_CLASSES:
            return EligibilityCheckResult(
                indicator_id=indicator_id,
                eligible=True,
                eligibility_class=ind.eligibility,
            )
        return EligibilityCheckResult(
            indicator_id=indicator_id,
            eligible=False,
            eligibility_class=ind.eligibility,
            reason=f"Indicator '{indicator_id}' has non-scorable eligibility '{ind.eligibility}'.",
        )

    if indicator_id in spec.excluded_and_contextual_indicators:
        exc = spec.excluded_and_contextual_indicators[indicator_id]
        return EligibilityCheckResult(
            indicator_id=indicator_id,
            eligible=False,
            eligibility_class=exc["eligibility"],
            reason=f"Indicator '{indicator_id}' is excluded ({exc['missingness_state']}).",
        )

    return EligibilityCheckResult(
        indicator_id=indicator_id,
        eligible=False,
        eligibility_class="Unknown",
        reason=f"Indicator '{indicator_id}' is not registered in V0.1 configuration.",
    )


def _season_for_month(month: int, seasons_cfg: dict[str, list[int]]) -> str:
    for season_name, months in seasons_cfg.items():
        if month in months:
            return season_name
    raise ValueError(f"Month {month} does not map to any configured season.")


def _calendar_days_in_window(win_start: date, win_end: date, seasons_cfg: dict[str, list[int]]) -> dict[str, int]:
    from datetime import timedelta

    counts: dict[str, int] = {k: 0 for k in seasons_cfg}
    cur = win_start
    while cur <= win_end:
        counts[_season_for_month(cur.month, seasons_cfg)] += 1
        cur += timedelta(days=1)
    return counts


def select_ndvi_record(bundle: LocalityInputBundle, ind: IndicatorSpec) -> NdviInputRecord | None:
    """Pick the latest Sentinel-2 NDVI record matching the locked Post-Monsoon season & baseline."""
    req_tag = ind.temporal_rules.get("required_season_tag")
    min_pb = float(ind.temporal_rules.get("min_processing_baseline", 4.0))
    max_cloud = float(ind.temporal_rules.get("max_cloud_pct", 15.0))
    valid_months = set(ind.temporal_rules.get("season_window_months", [10, 11]))

    candidates = []
    for rec in bundle.ndvi_observations:
        if rec.acquisition_date > bundle.score_as_of_date:
            continue
        if req_tag and rec.season_tag != req_tag:
            continue
        if rec.acquisition_date.month not in valid_months:
            continue
        try:
            pb = float(rec.processing_baseline) if rec.processing_baseline is not None else 0.0
        except ValueError:
            pb = 0.0
        if pb < min_pb:
            continue
        if rec.cloud_pct is not None and rec.cloud_pct > max_cloud:
            continue
        if rec.veg_pct_gt_0_20 is None:
            continue
        candidates.append(rec)

    if not candidates:
        return None
    candidates.sort(key=lambda r: r.acquisition_date, reverse=True)
    return candidates[0]


def validate_temporal_coverage(
    indicator_id: str,
    bundle: LocalityInputBundle,
    spec: ScoringSpec,
    station_index: int = 0,
) -> TemporalValidationResult:
    """Validate temporal alignment, seasonal completeness, and staleness limits."""
    ind = spec.indicators[indicator_id]
    as_of = bundle.score_as_of_date

    if indicator_id == "IND-AQI-01":
        rules = ind.temporal_rules
        win_start = date.fromisoformat(rules["window_start"])
        win_end = min(date.fromisoformat(rules["window_end"]), as_of)
        period_str = f"{win_start.isoformat()} to {win_end.isoformat()}"

        if station_index >= len(bundle.aqi_stations):
            return TemporalValidationResult(
                indicator_id=indicator_id,
                passed=False,
                missingness_status="NO_OBSERVATIONS",
                observation_period=period_str,
                limitations=["No associated CPCB monitoring station available."],
            )

        stn = bundle.aqi_stations[station_index]
        seasons_cfg: dict[str, list[int]] = rules["seasons"]
        min_pct = float(rules["min_seasonal_coverage_pct"])
        min_pol = int(rules["min_pollutants_per_day"])
        allowed_pols = set(ind.included_pollutants)
        req_period = ind.averaging_period or "24H"

        # Group valid observations by observed_date inside the configured 12M window
        by_date: dict[date, set[str]] = {}
        latest_obs: date | None = None
        for row in stn.observations:
            if row.observed_date < win_start or row.observed_date > win_end:
                continue
            if row.averaging_period != req_period:
                continue
            if row.pollutant_code not in allowed_pols:
                continue
            if row.value is None or row.value < 0:
                continue
            by_date.setdefault(row.observed_date, set()).add(row.pollutant_code)
            if latest_obs is None or row.observed_date > latest_obs:
                latest_obs = row.observed_date

        if not by_date or latest_obs is None:
            return TemporalValidationResult(
                indicator_id=indicator_id,
                passed=False,
                missingness_status="NO_OBSERVATIONS",
                observation_period=period_str,
                limitations=[f"No valid 24H CPCB observations for station '{stn.location_name or stn.station_code}'."],
            )

        eligible_days_by_season: dict[str, int] = {k: 0 for k in seasons_cfg}
        for obs_d, pols in by_date.items():
            has_pm = ("PM2.5" in pols) or ("PM10" in pols)
            if len(pols) >= min_pol and has_pm:
                s_name = _season_for_month(obs_d.month, seasons_cfg)
                eligible_days_by_season[s_name] += 1

        cal_days = _calendar_days_in_window(win_start, win_end, seasons_cfg)
        season_pcts: dict[str, float] = {}
        failed_seasons: list[str] = []
        for s_name, tot_days in cal_days.items():
            pct = (eligible_days_by_season[s_name] / tot_days * 100.0) if tot_days > 0 else 0.0
            season_pcts[s_name] = round(pct, 2)
            if tot_days == 0 or pct < min_pct:
                failed_seasons.append(f"{s_name} ({eligible_days_by_season[s_name]}/{tot_days} days = {pct:.1f}%)")

        age_days = max(0, (as_of - latest_obs).days)
        max_elig = ind.staleness_limits["max_age_days_eligible"]
        max_cond = ind.staleness_limits["max_age_days_conditional"]

        if failed_seasons:
            return TemporalValidationResult(
                indicator_id=indicator_id,
                passed=False,
                missingness_status="INSUFFICIENT_COVERAGE",
                observation_period=period_str,
                latest_observation_date=latest_obs,
                age_days=age_days,
                details={"seasonal_coverage_pct": season_pcts, "eligible_days": eligible_days_by_season},
                limitations=[f"Failed >= {min_pct:.0f}% seasonal AQI coverage in: {', '.join(failed_seasons)}."],
            )

        if age_days > max_cond:
            return TemporalValidationResult(
                indicator_id=indicator_id,
                passed=False,
                missingness_status="INSUFFICIENT_COVERAGE",
                observation_period=period_str,
                latest_observation_date=latest_obs,
                age_days=age_days,
                details={"seasonal_coverage_pct": season_pcts},
                limitations=[f"AQI observations are {age_days} days old (> {max_cond}d staleness limit)."],
            )

        is_stale = age_days > max_elig
        lims = []
        if is_stale:
            lims.append(f"STALE_WINDOW: Latest AQI observation is {age_days} days old (> {max_elig}d target).")
        return TemporalValidationResult(
            indicator_id=indicator_id,
            passed=True,
            is_stale_warning=is_stale,
            observation_period=period_str,
            latest_observation_date=latest_obs,
            age_days=age_days,
            details={"seasonal_coverage_pct": season_pcts, "eligible_days": eligible_days_by_season},
            limitations=lims,
        )

    if indicator_id == "IND-GRN-01":
        rec = select_ndvi_record(bundle, ind)
        if rec is None:
            return TemporalValidationResult(
                indicator_id=indicator_id,
                passed=False,
                missingness_status="INSUFFICIENT_COVERAGE",
                observation_period="No qualifying Post-Monsoon PB>=4.00 scene",
                limitations=["No Sentinel-2 L2A Post-Monsoon observation met PB>=4.00 and <=15% cloud rules."],
            )
        age_days = max(0, (as_of - rec.acquisition_date).days)
        max_elig = ind.staleness_limits["max_age_days_eligible"]
        max_cond = ind.staleness_limits["max_age_days_conditional"]
        if age_days > max_cond:
            return TemporalValidationResult(
                indicator_id=indicator_id,
                passed=False,
                missingness_status="INSUFFICIENT_COVERAGE",
                observation_period=f"{rec.acquisition_date.isoformat()} ({rec.season_tag})",
                latest_observation_date=rec.acquisition_date,
                age_days=age_days,
                limitations=[f"Sentinel-2 scene is {age_days} days old (> {max_cond}d staleness limit)."],
            )
        is_stale = age_days > max_elig
        lims = [f"STALE_NDVI: Scene age {age_days} days (> {max_elig}d target)."] if is_stale else []
        return TemporalValidationResult(
            indicator_id=indicator_id,
            passed=True,
            is_stale_warning=is_stale,
            observation_period=f"{rec.acquisition_date.isoformat()} ({rec.season_tag})",
            latest_observation_date=rec.acquisition_date,
            age_days=age_days,
            details={"scene_id": rec.scene_id, "processing_baseline": rec.processing_baseline, "cloud_pct": rec.cloud_pct},
            limitations=lims,
        )

    # Spatial snapshots (Education, Healthcare, Operational Transit)
    snapshot_dates = {
        "IND-EDU-01": date(2026, 12, 3),
        "IND-HC-01": date(2026, 12, 3),
        "IND-HC-02": date(2026, 12, 3),
        "IND-TRN-01": date(2026, 12, 6),
        "IND-TRN-02": date(2026, 12, 6),
    }
    snap_date = snapshot_dates.get(indicator_id, as_of)
    age_days = max(0, (as_of - snap_date).days)
    max_elig = ind.staleness_limits["max_age_days_eligible"]
    max_cond = ind.staleness_limits["max_age_days_conditional"]

    if age_days > max_cond:
        return TemporalValidationResult(
            indicator_id=indicator_id,
            passed=False,
            missingness_status="INSUFFICIENT_COVERAGE",
            observation_period=f"Snapshot {snap_date.isoformat()}",
            latest_observation_date=snap_date,
            age_days=age_days,
            limitations=[f"OSM snapshot is {age_days} days old (> {max_cond}d limit)."],
        )

    is_stale = age_days > max_elig
    lims = [f"STALE_SNAPSHOT: Snapshot is {age_days} days old (> {max_elig}d target)."] if is_stale else []
    return TemporalValidationResult(
        indicator_id=indicator_id,
        passed=True,
        is_stale_warning=is_stale,
        observation_period=f"Snapshot {snap_date.isoformat()}",
        latest_observation_date=snap_date,
        age_days=age_days,
        limitations=lims,
    )


def validate_geographic_eligibility(
    indicator_id: str,
    bundle: LocalityInputBundle,
    spec: ScoringSpec,
    station_index: int = 0,
) -> GeographicValidationResult:
    """Validate geographic resolution, coordinate confidence, and station proximity rules."""
    conf = bundle.coordinate_confidence.lower()
    if conf == "unknown":
        return GeographicValidationResult(
            indicator_id=indicator_id,
            passed=False,
            missingness_status="UNCERTAIN_GEOGRAPHIC_REFERENCE",
            geographic_resolution="unknown",
            confidence_tier="unknown",
            limitations=["Locality coordinate confidence is 'unknown'; spatial scoring suppressed."],
        )

    if indicator_id == "IND-AQI-01":
        if station_index >= len(bundle.aqi_stations):
            return GeographicValidationResult(
                indicator_id=indicator_id,
                passed=False,
                missingness_status="INSUFFICIENT_COVERAGE",
                geographic_resolution="monitoring_station",
                confidence_tier=conf,
                limitations=["No CPCB station-to-locality association found."],
            )
        stn = bundle.aqi_stations[station_index]
        dist_km = stn.distance_km
        aqi_rules = spec.missingness_and_coverage_policy["domain_rules"]["air_quality"]
        max_full = float(aqi_rules["max_station_distance_km_full"])
        max_lim = float(aqi_rules["max_station_distance_km_limited"])

        if dist_km > max_lim:
            return GeographicValidationResult(
                indicator_id=indicator_id,
                passed=False,
                missingness_status="INSUFFICIENT_COVERAGE",
                geographic_resolution="monitoring_station",
                confidence_tier=conf,
                proxy_distance_km=dist_km,
                limitations=[f"Nearest station '{stn.location_name}' is {dist_km:.3f} km away (> {max_lim:.1f} km cutoff)."],
            )

        lims: list[str] = [
            f"Station-level 24H CPCB reading from '{stn.location_name or stn.station_code}' ({dist_km:.3f} km geodesic proxy), not an in-locality sensor."
        ]
        is_limited = False
        if dist_km > max_full:
            is_limited = True
            lims.append(f"WEAK COVERAGE: Nearest CPCB station is {dist_km:.3f} km away (> {max_full:.1f} km threshold).")
        if bundle.locality_code == "vaishali":
            is_limited = True
            lims.append("Clustered station: Vaishali shares Indirapuram station (2.288 km).")
        if conf == "low":
            is_limited = True
            lims.append(f"LOW GEOGRAPHIC CONFIDENCE: {bundle.locality_name} uses an OSM proxy point ({bundle.coordinate_source}).")

        return GeographicValidationResult(
            indicator_id=indicator_id,
            passed=True,
            is_limited_coverage=is_limited,
            geographic_resolution="monitoring_station",
            confidence_tier=conf,
            proxy_distance_km=dist_km,
            limitations=lims,
        )

    # NDVI & OSM spatial indicators
    geo_res = "1.5km_buffer_epsg32643" if indicator_id == "IND-GRN-01" else "point_wgs84_geodesic"
    lims = []
    is_limited = False
    if conf == "low":
        is_limited = True
        lims.append(f"LOW GEOGRAPHIC CONFIDENCE: {bundle.locality_name} uses an OSM metro-station proxy ({bundle.coordinate_source}).")
    if indicator_id in {"IND-EDU-01", "IND-HC-01", "IND-HC-02", "IND-TRN-01", "IND-TRN-02"}:
        lims.append("Straight-line WGS84 geodesic distance only (not road travel time or capacity).")
    if indicator_id == "IND-TRN-01" and conf == "low":
        lims.append("Mohan Nagar proxy sits on Mohan Nagar Metro node (0.000 km artifact).")

    return GeographicValidationResult(
        indicator_id=indicator_id,
        passed=True,
        is_limited_coverage=is_limited,
        geographic_resolution=geo_res,
        confidence_tier=conf,
        limitations=lims,
    )

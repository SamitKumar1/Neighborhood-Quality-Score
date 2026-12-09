"""Comprehensive automated tests for V0.1 Current Quality scoring engine & golden-value check."""

import json
import zipfile
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

from fastapi.testclient import TestClient

from app.database.connection import SessionLocal
from app.main import app
from app.scoring.config_loader import load_scoring_spec
from app.scoring.engine import CurrentQualityScoringEngine
from app.scoring.input_retriever import ScoringInputRetriever
from app.scoring.validators import validate_input_eligibility

REPO_ROOT = Path(__file__).resolve().parents[3]
GOLDEN_XLSX = REPO_ROOT / "docs" / "phase5_golden_value_vasundhara.xlsx"
GOLDEN_SNAPSHOT = REPO_ROOT / "backend" / "research" / "phase5_golden" / "vasundhara_input_snapshot.json"

client = TestClient(app)


def test_config_loads_and_enforces_v01_invariants():
    spec = load_scoring_spec()
    assert spec.methodology_version == "v0.1-frozen"
    assert spec.weight_label == "V1 survey/literature-informed weights"
    assert len(spec.domains) == 5
    assert len(spec.indicators) == 7
    assert abs(sum(d.weight for d in spec.domains) - 1.0) < 1e-9
    for excluded_id in ("IND-WAT-01", "IND-PWR-01", "IND-CRM-01", "IND-FUT-01", "IND-PRC-01"):
        res = validate_input_eligibility(excluded_id, spec)
        assert not res.eligible


def test_evaluate_all_five_canonical_localities_deterministic():
    engine = CurrentQualityScoringEngine()
    with SessionLocal() as s:
        r1 = engine.evaluate_all_localities(s)
        r2 = engine.evaluate_all_localities(s)

    assert len(r1) == 5
    by_code = {r.locality_code: r for r in r1}
    assert set(by_code.keys()) == {"vasundhara", "vaishali", "indirapuram", "pratap-vihar", "mohan-nagar"}

    # Determinism check
    for a, b in zip(r1, r2):
        assert a.central_score_exact == b.central_score_exact
        assert a.publication_state == b.publication_state
        assert a.sensitivity_min == b.sensitivity_min
        assert a.sensitivity_max == b.sensitivity_max

    # Publication state and locality-specific caveats preserved
    assert by_code["vasundhara"].publication_state == "SCORE_AVAILABLE"
    assert by_code["indirapuram"].publication_state == "SCORE_AVAILABLE"
    assert by_code["vaishali"].publication_state == "SCORE_AVAILABLE_WITH_LIMITATIONS"
    assert by_code["mohan-nagar"].publication_state == "SCORE_AVAILABLE_WITH_LIMITATIONS"
    assert by_code["pratap-vihar"].publication_state == "SCORE_AVAILABLE_WITH_LIMITATIONS"

    # Excluded domains remain non-numeric and never zero-imputed
    for r in r1:
        assert "IND-WAT-01" in r.excluded_domains_status
        assert "IND-PWR-01" in r.excluded_domains_status
        assert r.coverage.available_domain_count == 5
        assert r.central_score is not None
        assert r.sensitivity_min <= r.central_score <= r.sensitivity_max


def test_suppression_when_mandatory_domain_fails():
    engine = CurrentQualityScoringEngine()
    with SessionLocal() as s:
        loc = ScoringInputRetriever.fetch_locality_by_code(s, "vasundhara")
        bundle = ScoringInputRetriever.build_bundle(s, loc, date(2026, 12, 1))

    # Drop NDVI observations -> mandatory green_environment fails -> overall score MUST suppress
    no_ndvi = bundle.model_copy(update={"ndvi_observations": []})
    res = engine.score_bundle(no_ndvi)
    assert res.publication_state == "SCORE_SUPPRESSED"
    assert res.suppression.score_suppressed is True
    assert res.central_score is None
    assert res.sensitivity_min is None
    assert "green_environment" in res.coverage.missing_mandatory_domains

    # Drop AQI observations -> mandatory air_quality fails -> overall score MUST suppress
    no_aqi = bundle.model_copy(update={"aqi_stations": []})
    res_aqi = engine.score_bundle(no_aqi)
    assert res_aqi.publication_state == "SCORE_SUPPRESSED"
    assert res_aqi.central_score is None
    assert "air_quality" in res_aqi.coverage.missing_mandatory_domains


def test_single_non_mandatory_domain_renormalization_and_multi_domain_suppression():
    engine = CurrentQualityScoringEngine()
    with SessionLocal() as s:
        loc = ScoringInputRetriever.fetch_locality_by_code(s, "vasundhara")
        bundle = ScoringInputRetriever.build_bundle(s, loc, date(2026, 12, 1))

    # Remove school coordinates -> education missing -> single non-mandatory domain renormalized
    no_edu = bundle.model_copy(update={"education_distances": []})
    # Note: empty distances gives decay=0 unless missing/unavailable; simulate missing by setting invalid coordinate?
    # Wait: verify what happens when 0 schools exist vs when school eligibility fails;
    # In V0.1, if a non-mandatory domain has 0 facilities in radius, A=0 -> score=0, whereas
    # if transit or healthcare has unknown/no facilities AND failed eligibility, let's test via date staleness
    # or missing mandatory hospital. Dropping all hospitals suppresses healthcare (mandatory IND-HC-01?
    # Wait: compute_accessibility_indicator returns A=0 if empty list! To simulate missing source/insufficient coverage,
    # remove clinics (still valid hospital) vs drop both education & healthcare -> 2 domains missing -> suppressed!)
    # Let's test AQI > 10km cutoff -> suppresses mandatory air_quality
    far_aqi_stns = [st.model_copy(update={"distance_km": 12.5}) for st in bundle.aqi_stations]
    res_far = engine.score_bundle(bundle.model_copy(update={"aqi_stations": far_aqi_stns}))
    assert res_far.publication_state == "SCORE_SUPPRESSED"
    assert res_far.central_score is None

    # Test Low/unknown coordinate confidence -> suppresses all spatial domains
    unknown_loc = bundle.model_copy(update={"coordinate_confidence": "unknown"})
    res_unk = engine.score_bundle(unknown_loc)
    assert res_unk.publication_state == "SCORE_SUPPRESSED"
    assert res_unk.central_score is None

    # Test single non-mandatory domain renormalization (4/5 domains valid) vs 2 missing (3/5 -> suppressed)
    from app.scoring.aggregator import (
        apply_domain_renormalization,
        apply_weights_and_aggregate_domains,
        compute_overall_from_domains,
        evaluate_coverage,
        evaluate_suppression,
    )

    spec = load_scoring_spec()
    s0 = next(sc for sc in spec.scenarios if sc.id == "S0")
    base_inds = [engine._evaluate_indicator(ind_id, bundle, s0) for ind_id in spec.indicators]
    # Simulate IND-EDU-01 unavailable (single non-mandatory domain missing)
    one_missing = [
        r.model_copy(update={"available": False, "normalized_value": None, "validation_status": "suppressed", "missingness_status": "INSUFFICIENT_COVERAGE"})
        if r.indicator_id == "IND-EDU-01"
        else r
        for r in base_inds
    ]
    doms1 = apply_weights_and_aggregate_domains(one_missing, spec, scenario=s0)
    cov1 = evaluate_coverage(doms1, spec)
    assert cov1.renormalization_applied is True
    assert cov1.available_domain_count == 4
    doms1_renorm = apply_domain_renormalization(doms1, cov1)
    aqi_dom = next(d for d in doms1_renorm if d.domain_id == "air_quality")
    assert abs(aqi_dom.effective_weight - (0.25 / 0.85)) < 1e-5
    sup1 = evaluate_suppression(doms1_renorm, cov1, "high", 8, spec)
    assert sup1.publication_state == "SCORE_AVAILABLE_WITH_LIMITATIONS"
    assert sup1.score_suppressed is False
    assert compute_overall_from_domains(doms1_renorm) is not None

    # Simulate 2 non-mandatory domains missing (EDU + HC) -> 3/5 domains (<4) -> suppressed
    two_missing = [
        r.model_copy(update={"available": False, "normalized_value": None, "validation_status": "suppressed", "missingness_status": "INSUFFICIENT_COVERAGE"})
        if r.indicator_id in {"IND-EDU-01", "IND-HC-01"}
        else r
        for r in base_inds
    ]
    doms2 = apply_weights_and_aggregate_domains(two_missing, spec, scenario=s0)
    cov2 = evaluate_coverage(doms2, spec)
    assert cov2.renormalization_applied is False
    assert cov2.available_domain_count == 3
    sup2 = evaluate_suppression(doms2, cov2, "high", 8, spec)
    assert sup2.publication_state == "SCORE_SUPPRESSED"
    assert sup2.score_suppressed is True


def test_temporal_staleness_and_cutoff_rules():
    engine = CurrentQualityScoringEngine()
    with SessionLocal() as s:
        loc = ScoringInputRetriever.fetch_locality_by_code(s, "vasundhara")
        # 120 days past 2026-11-30 (>90d target, <=180d conditional limit) -> stale warning, still scored
        bundle_warn = ScoringInputRetriever.build_bundle(s, loc, date(2027, 3, 30))
        res_warn = engine.score_bundle(bundle_warn)
        assert res_warn.publication_state == "SCORE_AVAILABLE_WITH_LIMITATIONS"
        assert res_warn.central_score is not None
        assert any("STALE_WINDOW" in lim for lim in res_warn.suppression.limitations)

        # 210 days past 2026-11-30 (>180d AQI limit) -> AQI suppressed -> overall score suppressed
        bundle_stale = ScoringInputRetriever.build_bundle(s, loc, date(2027, 6, 30))
        res_stale = engine.score_bundle(bundle_stale)
        assert res_stale.publication_state == "SCORE_SUPPRESSED"
        assert res_stale.central_score is None


def test_golden_value_spreadsheet_matches_engine():
    """Verify live .xlsx golden-value workbook formulas & cached outputs match engine within 1e-4."""
    assert GOLDEN_XLSX.exists(), "Golden-value Excel workbook missing"
    assert GOLDEN_SNAPSHOT.exists(), "Golden-value input snapshot missing"

    ns = {"main": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(GOLDEN_XLSX, "r") as zf:
        sheet1_xml = ET.fromstring(zf.read("xl/worksheets/sheet1.xml"))
        sheet2_xml = ET.fromstring(zf.read("xl/worksheets/sheet2.xml"))

    def _cell_map(root):
        out = {}
        for c in root.findall(".//main:c", ns):
            ref = c.attrib["r"]
            v = c.find("main:v", ns)
            f = c.find("main:f", ns)
            out[ref] = {"v": v.text if v is not None else None, "f": f.text if f is not None else None}
        return out

    s1 = _cell_map(sheet1_xml)
    s2 = _cell_map(sheet2_xml)

    # Confirm real Excel formulas exist in the workbook (not hardcoded static values)
    assert s1["D2"]["f"] == "AQI_Seasonal_Summary!C7"
    assert s1["E7"]["f"] == "SUM(E2:E6)"
    assert s1["E8"]["f"] == "ROUND(E7,0)"
    assert s2["C6"]["f"] == "AVERAGE(C2:C5)"

    xlsx_domain_scores = {
        "air_quality": float(s1["D2"]["v"]),
        "operational_transit": float(s1["D3"]["v"]),
        "healthcare": float(s1["D4"]["v"]),
        "education": float(s1["D5"]["v"]),
        "green_environment": float(s1["D6"]["v"]),
    }
    xlsx_overall_exact = float(s1["E7"]["v"])
    xlsx_overall_rounded = int(round(float(s1["E8"]["v"])))

    engine = CurrentQualityScoringEngine()
    with SessionLocal() as s:
        eng = engine.evaluate_locality(s, "vasundhara", score_as_of_date=date(2026, 12, 1))

    assert eng is not None
    assert eng.central_score == xlsx_overall_rounded
    assert abs(eng.central_score_exact - xlsx_overall_exact) <= 1e-4
    for dom in eng.domains:
        assert abs(dom.raw_score - xlsx_domain_scores[dom.domain_id]) <= 1e-4


def test_scoring_api_endpoints_delegate_cleanly():
    res_all = client.get("/api/v1/scores/current")
    assert res_all.status_code == 200
    payload = res_all.json()
    assert len(payload) == 5

    res_one = client.get("/api/v1/localities/vasundhara/current-score")
    assert res_one.status_code == 200
    one = res_one.json()
    assert one["methodology_version"] == "v0.1-frozen"
    assert one["weight_label"] == "V1 survey/literature-informed weights"
    assert one["central_score"] == 57
    assert one["score_tier"] == "Moderate"
    assert "Water availability and power reliability are not included" in one["explanation"]["mandatory_scope_disclosure"]

    missing = client.get("/api/v1/localities/not-a-locality/current-score")
    assert missing.status_code == 404

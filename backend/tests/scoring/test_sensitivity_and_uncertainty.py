"""Automated tests for Task 5.5 Sensitivity Suite, Ranking Stability, and N=500 Geographic Uncertainty."""

from fastapi.testclient import TestClient

from app.database.connection import SessionLocal
from app.main import app
from app.scoring.sensitivity import run_geographic_uncertainty, run_sensitivity_suite

client = TestClient(app)


def test_sensitivity_suite_and_ranking_stability():
    with SessionLocal() as s:
        report = run_sensitivity_suite(s)

    assert report.methodology_version == "v0.1-frozen"
    assert report.scenario_count == 14
    assert len(report.localities) == 5

    by_code = {loc.locality_code: loc for loc in report.localities}
    assert by_code["vaishali"].rank_frequencies["rank_1"] == 14
    assert by_code["pratap-vihar"].rank_frequencies["rank_5"] == 14
    # Vasundhara & Indirapuram swap ranks #2 and #3 under sensitivity scenarios
    assert by_code["vasundhara"].rank_min == 2
    assert by_code["vasundhara"].rank_max == 3
    assert by_code["indirapuram"].rank_min == 2
    assert by_code["indirapuram"].rank_max == 3
    assert by_code["mohan-nagar"].extended_spread >= 10
    assert by_code["mohan-nagar"].renormalized_drop_scores["drop_operational_transit"] == 49


def test_mohan_nagar_geographic_uncertainty_500_draws_reproducible():
    with SessionLocal() as s:
        g1 = run_geographic_uncertainty(s, "mohan-nagar", radius_km=1.0, n_draws=500, seed=42)
        g2 = run_geographic_uncertainty(s, "mohan-nagar", radius_km=1.0, n_draws=500, seed=42)

    assert g1.repetitions == 500
    assert g1.seed == 42
    # Exact reproducibility
    assert g1.score_min == g2.score_min
    assert g1.score_max == g2.score_max
    assert g1.score_median == g2.score_median

    # Mohan Nagar exhibits meaningful spatial sensitivity across 1 km disk
    assert g1.score_min < 50.0 < g1.score_max
    assert g1.score_spread > 5.0
    assert g1.indicator_distributions["IND-EDU-01"]["spread"] > 15.0
    assert "SCORE_AVAILABLE_WITH_LIMITATIONS" in g1.publication_implication


def test_sensitivity_and_uncertainty_api_endpoints():
    res_s = client.get("/api/v1/scores/sensitivity")
    assert res_s.status_code == 200
    assert res_s.json()["scenario_count"] == 14
    assert len(res_s.json()["localities"]) == 5

    res_g = client.get("/api/v1/scores/geographic-uncertainty")
    assert res_g.status_code == 200
    items = res_g.json()
    assert len(items) == 3
    assert items[0]["locality_code"] == "mohan-nagar"
    assert items[0]["repetitions"] == 500

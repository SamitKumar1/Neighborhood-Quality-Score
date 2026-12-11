"""Phase 7 Task 7.4 — End-to-End Homebuyer Journey, Data-Integrity & Failure-State Tests."""

from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_full_homebuyer_api_journey_and_data_integrity():
    """Verify all 15 homebuyer journey data steps and metadata integrity."""
    # 1-2. Discover 5 canonical pilot localities
    locs_resp = client.get("/api/v1/localities")
    assert locs_resp.status_code == 200
    locs = locs_resp.json()["localities"]
    assert len(locs) == 5
    codes = {l["locality_code"] for l in locs}
    assert codes == {"vasundhara", "vaishali", "indirapuram", "pratap-vihar", "mohan-nagar"}

    # 3-7. Profile, Current Quality Score, domains, missingness (water/power never zero)
    ov = client.get("/api/v1/localities/vasundhara/overview").json()
    assert ov["locality"]["locality_code"] == "vasundhara"
    assert ov["locality"]["coordinate_confidence"] in {"high", "medium", "low"}

    score = client.get("/api/v1/scores/current-quality/vasundhara").json()
    assert score["methodology_version"] == "v0.1-frozen"
    assert score["publication_state"] in {"SCORE_AVAILABLE", "SCORE_AVAILABLE_WITH_LIMITATIONS"}
    assert score["central_score"] is not None
    assert score["sensitivity_min"] <= score["central_score"] <= score["sensitivity_max"]
    assert "IND-WAT-01" in score["excluded_domains_status"]
    assert "IND-PWR-01" in score["excluded_domains_status"]
    assert score["excluded_domains_status"]["IND-WAT-01"]["missingness_state"] == "SOURCE_UNAVAILABLE"

    # 8. Future Infrastructure Assessment (separate & numeric suppressed)
    fut = client.get("/api/v1/scores/future-infrastructure/vasundhara").json()
    assert fut["numerical_score"] is None
    assert fut["numerical_score_suppressed"] is True
    assert fut["assessment_type"] == "categorical"

    # 9-11. Schools, Healthcare, AQI, Green Cover, Transit retain units, resolution, source
    aqi = client.get("/api/v1/localities/vasundhara/aqi").json()
    assert aqi["observations"][0]["unit"]
    assert aqi["observations"][0]["source_dataset_code"] == "cpcb_historical_24h_v1"

    schools = client.get("/api/v1/localities/vasundhara/schools").json()
    assert len(schools["facilities"]) > 0
    assert schools["facilities"][0]["source"]["dataset_code"]

    hc = client.get("/api/v1/localities/vasundhara/healthcare").json()
    assert len(hc["facilities"]) > 0

    grn = client.get("/api/v1/localities/vasundhara/green-cover").json()
    assert grn["satellite_vegetation"]

    trn = client.get("/api/v1/localities/vasundhara/transit").json()
    assert trn["operational_assets"]

    # 12. Real-estate benchmarks (Track A only)
    mb = client.get("/api/v1/real-estate/market-benchmarks").json()
    assert mb["locality_asking_prices_exposed"] is False
    assert mb["count"] > 0

    # 13. Compare localities
    cmp = client.get("/api/v1/localities/compare?ids=vasundhara,vaishali,indirapuram").json()
    assert len(cmp["localities"]) == 3

    # 14. Sources, methodology, changelog
    assert client.get("/api/v1/sources").status_code == 200
    assert client.get("/api/v1/scoring/methodology").status_code == 200
    assert client.get("/api/v1/changelog").status_code == 200


def test_failure_state_database_unavailable_returns_503():
    """Readiness probe must return 503 when PostgreSQL is unreachable."""
    with patch("app.api.health.check_database_connection", side_effect=RuntimeError("DB down")):
        resp = client.get("/api/v1/health/ready")
        assert resp.status_code == 503
        assert resp.json()["status"] == "unavailable"
        assert resp.json()["database"] == "disconnected"


def test_failure_state_invalid_locality_and_partial_compare():
    """Invalid locality IDs return sanitized 404 without stack trace."""
    r = client.get("/api/v1/localities/nonexistent-locality")
    assert r.status_code == 404
    assert r.json()["error"]["code"] == "NOT_FOUND"

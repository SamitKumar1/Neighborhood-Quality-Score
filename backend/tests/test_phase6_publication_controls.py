"""Task 6.6 end-to-end publication control & Track A/B isolation tests."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_real_estate_market_benchmarks_public_track_only():
    resp = client.get("/api/v1/real-estate/market-benchmarks")
    assert resp.status_code == 200
    body = resp.json()
    assert body["publication_track"] == "Track A (Public Product)"
    assert body["locality_asking_prices_exposed"] is False
    assert body["count"] > 0
    dataset_codes = {b["source_dataset_code"] for b in body["market_benchmarks"]}
    assert "99acres_asking_prices_v1" not in dataset_codes
    assert dataset_codes <= {"nhb_residex_ghaziabad_v1", "rbi_hpi_delhi_v1"}


def test_real_estate_methodology_reflects_ml_deferral_and_backtest():
    resp = client.get("/api/v1/real-estate/methodology")
    assert resp.status_code == 200
    body = resp.json()
    assert body["independent_from_phase5"] is True
    assert body["locality_asking_prices_status"]["public_api_exposed"] is False
    assert body["infrastructure_backtest_status"]["verdict"] == "negative_inconclusive"
    assert body["growth_outlook_ml_status"]["gate4_status"] == "DEFERRED_FAILED_THRESHOLDS"
    assert body["growth_outlook_ml_status"]["xgboost_status"] == "INELIGIBLE_NOT_ATTEMPTED"


def test_real_estate_infrastructure_milestones_and_no_prediction_endpoint():
    locs = client.get("/api/v1/localities").json()["localities"]
    loc_id = locs[0]["locality_code"]

    ms_resp = client.get(f"/api/v1/real-estate/{loc_id}/infrastructure-milestones")
    assert ms_resp.status_code == 200
    ms_body = ms_resp.json()
    assert len(ms_body["milestones"]) >= 7
    assert "99acres" not in str(ms_body).lower()

    # Restricted / deferred endpoints must not exist
    assert client.get(f"/api/v1/real-estate/{loc_id}/growth-outlook").status_code == 404
    assert client.get(f"/api/v1/real-estate/{loc_id}/historical").status_code == 404

    # Existing property-prices endpoint must still gate locality asking prices
    pp_resp = client.get(f"/api/v1/localities/{loc_id}/property-prices")
    assert pp_resp.status_code == 200
    pp_body = pp_resp.json()
    assert pp_body["locality_prices_status"] == "SOURCE_NOT_CLEARED"
    assert pp_body["eligible_locality_observations"] == []

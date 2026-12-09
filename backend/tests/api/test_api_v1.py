"""Comprehensive API, DB integration, disclosure, and 99acres publication-gate tests."""

from fastapi.testclient import TestClient

from app.database.connection import SessionLocal
from app.main import app
from app.services.publication_policy import PublicationPolicy

client = TestClient(app)


def test_openapi_schema_loads():
    res = client.get("/openapi.json")
    assert res.status_code == 200
    paths = res.json()["paths"]
    for expected in (
        "/api/v1/health",
        "/api/v1/localities",
        "/api/v1/localities/compare",
        "/api/v1/localities/{locality_id}",
        "/api/v1/localities/{locality_id}/overview",
        "/api/v1/localities/{locality_id}/aqi",
        "/api/v1/localities/{locality_id}/schools",
        "/api/v1/localities/{locality_id}/healthcare",
        "/api/v1/localities/{locality_id}/green-cover",
        "/api/v1/localities/{locality_id}/transit",
        "/api/v1/localities/{locality_id}/crime",
        "/api/v1/localities/{locality_id}/property-prices",
        "/api/v1/sources",
    ):
        assert expected in paths


def test_list_and_detail_localities_and_404():
    res = client.get("/api/v1/localities")
    assert res.status_code == 200
    data = res.json()
    assert data["count"] == 5
    codes = {l["locality_code"]: l for l in data["localities"]}
    assert set(codes.keys()) == {"vasundhara", "vaishali", "indirapuram", "pratap-vihar", "mohan-nagar"}
    assert codes["mohan-nagar"]["coordinate_confidence"] == "low"
    assert codes["mohan-nagar"]["boundary_availability_status"] == "unavailable"

    det = client.get("/api/v1/localities/mohan-nagar")
    assert det.status_code == 200
    assert det.json()["coordinate_confidence"] == "low"
    assert "water" in det.json()["unavailable_domains"]

    missing = client.get("/api/v1/localities/does-not-exist")
    assert missing.status_code == 404
    assert missing.json()["error"]["code"] == "NOT_FOUND"


def test_aqi_endpoint_and_pratap_vihar_weak_coverage():
    res = client.get("/api/v1/localities/pratap-vihar/aqi?limit=10")
    assert res.status_code == 200
    body = res.json()
    assert body["nearest_station"]["distance_km"] > 5.0
    assert "Poor coverage" in body["nearest_station"]["coverage_status"]
    assert body["metadata"]["geographic_resolution"] == "monitoring_station"
    assert any("WEAK COVERAGE" in lim for lim in body["metadata"]["limitations"])
    for obs in body["observations"]:
        assert obs["pollutant_code"] in {"PM2.5", "PM10", "NO2", "SO2", "NH3"}
        assert obs["geographic_resolution"] == "monitoring_station"

    bad_pol = client.get("/api/v1/localities/vasundhara/aqi?pollutant=CO")
    assert bad_pol.status_code == 400


def test_schools_and_healthcare_categories_separate():
    sch = client.get("/api/v1/localities/vasundhara/schools?radius_km=5")
    assert sch.status_code == 200
    s_body = sch.json()
    assert s_body["school_within_1km"] == 3
    assert s_body["category_distribution"]["college"] >= 1

    hc = client.get("/api/v1/localities/vasundhara/healthcare?radius_km=5")
    assert hc.status_code == 200
    h_body = hc.json()
    assert h_body["category_summary"]["hospital"]["within_1km"] == 1
    assert "clinic" in h_body["category_summary"]
    assert "pharmacy" in h_body["category_summary"]


def test_green_cover_ndvi_and_osm_separate():
    res = client.get("/api/v1/localities/vasundhara/green-cover")
    assert res.status_code == 200
    body = res.json()
    assert len(body["satellite_vegetation"]) == 3
    assert body["osm_pagination"]["total"] > 0
    assert any("separate" in l.lower() for l in body["metadata"]["limitations"])


def test_transit_operational_only():
    res = client.get("/api/v1/localities/vaishali/transit")
    assert res.status_code == 200
    body = res.json()
    assert body["nearest_metro_station"]["distance_km"] <= 0.6
    assert body["proposed_infrastructure_excluded"] == ["INFRA-08", "INFRA-09"]
    for asset in body["operational_assets"]:
        assert asset["operational_status"] in {"operational", "completed"}


def test_crime_macro_context_only():
    res = client.get("/api/v1/localities/indirapuram/crime?limit=5")
    assert res.status_code == 200
    body = res.json()
    assert body["metadata"]["geographic_resolution"] == "district_and_metro_city"
    assert "Not Locality-Level" in body["context_scope"]
    assert len(body["observations"]) > 0


def test_mandatory_99acres_publication_gate_across_all_endpoints():
    """Verify 99acres raw and derived data cannot leak through any public route or policy."""
    with SessionLocal() as session:
        assert PublicationPolicy.get_public_property_price_datasets(session) == []
        assert "99acres_asking_prices_v1" in PublicationPolicy.get_restricted_dataset_codes(session)

    # 1. Dedicated property-prices endpoint
    pp = client.get("/api/v1/localities/indirapuram/property-prices")
    assert pp.status_code == 200
    pp_body = pp.json()
    assert pp_body["locality_prices_status"] == "SOURCE_NOT_CLEARED"
    assert pp_body["eligible_locality_observations"] == []
    assert "99acres" not in str(pp_body["eligible_locality_observations"])

    # Verify NHB Ghaziabad and RBI Delhi retain exact geographic labels
    geos = {(b["provider"], b["geographic_area"], b["geographic_resolution"]) for b in pp_body["market_benchmarks"]}
    assert ("NHB", "Ghaziabad", "city") in geos
    assert ("RBI", "Delhi", "city") in geos
    assert len(pp_body["market_benchmarks"]) == 117

    # 2. Locality overview endpoint
    ov = client.get("/api/v1/localities/indirapuram/overview")
    assert ov.status_code == 200
    ov_body = ov.json()
    assert ov_body["property_market_context"]["locality_prices_status"] == "SOURCE_NOT_CLEARED"
    assert ov_body["unavailable_indicators"]["water_availability"] == "UNAVAILABLE"
    assert ov_body["unavailable_indicators"]["power_reliability"] == "UNAVAILABLE"

    # 3. Comparison endpoint
    cmp_res = client.get("/api/v1/localities/compare?ids=vasundhara,vaishali,mohan-nagar")
    assert cmp_res.status_code == 200
    cmp_body = cmp_res.json()
    assert len(cmp_body["localities"]) == 3
    for loc_ov in cmp_body["localities"]:
        assert loc_ov["property_market_context"]["locality_prices_status"] == "SOURCE_NOT_CLEARED"
        assert loc_ov["future_infrastructure_context"]["excluded_from_current_score"] is True
        assert loc_ov["future_infrastructure_context"]["proposed_projects_count"] == 2

    # 4. Sources metadata endpoint
    src_res = client.get("/api/v1/sources")
    assert src_res.status_code == 200
    by_code = {d["dataset_code"]: d for d in src_res.json()["datasets"]}
    assert by_code["99acres_asking_prices_v1"]["publication_eligibility"] == "gated_pending_licensing"


def test_geojson_geometries_and_future_infrastructure_endpoint():
    gc = client.get("/api/v1/localities/vasundhara/green-cover?limit=5").json()
    assert any(g.get("geometry") is not None for g in gc["osm_green_spaces"])

    tr = client.get("/api/v1/localities/vaishali/transit").json()
    assert any(a.get("geometry") is not None for a in tr["operational_assets"])

    fut = client.get("/api/v1/localities/indirapuram/future-infrastructure")
    assert fut.status_code == 200
    f_body = fut.json()
    codes = {p["project_code"] for p in f_body["projects"]}
    assert codes == {"INFRA-08", "INFRA-09"}
    for p in f_body["projects"]:
        assert p["status"] == "proposed"
        assert p["excluded_from_current_score"] is True
        assert p["has_verified_geometry"] is False
        assert p["last_verified_at"] is not None
        assert p["impact_source_dataset_code"] == "infra_project_impact_sample_v1"

    reg = client.get("/api/v1/future-infrastructure")
    assert reg.status_code == 200
    reg_body = reg.json()
    assert reg_body["count"] == 2
    assert {p["project_code"] for p in reg_body["projects"]} == {"INFRA-08", "INFRA-09"}
    for p in reg_body["projects"]:
        assert len(p["associated_localities"]) == 5
        assert p["excluded_from_current_score"] is True

    reg_all = client.get("/api/v1/future-infrastructure?include_operational=true")
    assert reg_all.status_code == 200
    assert reg_all.json()["count"] == 9


def test_five_locality_release_readiness_integrity():
    """Verify all 5 canonical pilot localities across every release-critical invariant."""
    expected_codes = {"vasundhara", "vaishali", "indirapuram", "pratap-vihar", "mohan-nagar"}
    all_cmp = client.get(f"/api/v1/localities/compare?ids={','.join(sorted(expected_codes))}")
    assert all_cmp.status_code == 200
    cmp_body = all_cmp.json()
    assert len(cmp_body["localities"]) == 5

    for code in expected_codes:
        ov = client.get(f"/api/v1/localities/{code}/overview").json()
        assert ov["unavailable_indicators"]["water_availability"] == "UNAVAILABLE"
        assert ov["unavailable_indicators"]["power_reliability"] == "UNAVAILABLE"
        assert ov["property_market_context"]["locality_prices_status"] == "SOURCE_NOT_CLEARED"
        if code == "mohan-nagar":
            assert ov["locality"]["coordinate_confidence"] == "low"
            assert any("proxy" in d.lower() for d in ov["disclosures"])

        aqi = client.get(f"/api/v1/localities/{code}/aqi?limit=20").json()
        assert aqi["nearest_station"] is not None
        if code == "pratap-vihar":
            assert aqi["nearest_station"]["distance_km"] > 5.0
            assert "Poor coverage" in aqi["nearest_station"]["coverage_status"]
        for obs in aqi["observations"]:
            assert obs["pollutant_code"] in {"PM2.5", "PM10", "NO2", "SO2", "NH3"}

        hc = client.get(f"/api/v1/localities/{code}/healthcare?radius_km=5").json()
        assert "hospital" in hc["category_summary"]
        assert "clinic" in hc["category_summary"]

        gc = client.get(f"/api/v1/localities/{code}/green-cover").json()
        assert len(gc["satellite_vegetation"]) > 0
        assert gc["osm_pagination"]["total"] > 0

        tr = client.get(f"/api/v1/localities/{code}/transit").json()
        assert tr["proposed_infrastructure_excluded"] == ["INFRA-08", "INFRA-09"]

        fut = client.get(f"/api/v1/localities/{code}/future-infrastructure").json()
        assert {p["project_code"] for p in fut["projects"]} == {"INFRA-08", "INFRA-09"}
        assert all(p["excluded_from_current_score"] is True for p in fut["projects"])

        pp = client.get(f"/api/v1/localities/{code}/property-prices").json()
        assert pp["locality_prices_status"] == "SOURCE_NOT_CLEARED"
        assert pp["eligible_locality_observations"] == []



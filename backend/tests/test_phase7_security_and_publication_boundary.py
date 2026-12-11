"""Phase 7 Task 7.2 — Automated Security & Publication-Boundary Enforcement Tests.

Build rule: Any failure in this suite indicates a security or publication-boundary
regression and must fail the build.
"""

from datetime import date
import uuid

from fastapi.testclient import TestClient
from sqlalchemy import select

from app.core.config import Settings
from app.database.connection import SessionLocal, engine
from app.main import _RATE_LIMIT_BUCKETS, app, settings
from app.models.core import DataSource, Locality, SourceDataset
from app.models.indicators import MarketBenchmark, PropertyPriceObservation
from app.models.infrastructure import InfrastructureProject, ProjectLocalityImpact

client = TestClient(app)

_PUBLIC_ENDPOINTS_FOR_VASUNDHARA = [
    "/api/v1/health",
    "/api/v1/localities",
    "/api/v1/localities/compare?ids=vasundhara,vaishali",
    "/api/v1/localities/vasundhara",
    "/api/v1/localities/vasundhara/overview",
    "/api/v1/localities/vasundhara/aqi",
    "/api/v1/localities/vasundhara/schools",
    "/api/v1/localities/vasundhara/healthcare",
    "/api/v1/localities/vasundhara/green-cover",
    "/api/v1/localities/vasundhara/transit",
    "/api/v1/localities/vasundhara/crime",
    "/api/v1/localities/vasundhara/property-prices",
    "/api/v1/localities/vasundhara/future-infrastructure",
    "/api/v1/future-infrastructure",
    "/api/v1/scores/current",
    "/api/v1/scores/current-quality/vasundhara",
    "/api/v1/scores/current-quality/vasundhara/breakdown",
    "/api/v1/scores/current-quality/vasundhara/history",
    "/api/v1/scores/future",
    "/api/v1/scores/future-infrastructure/vasundhara",
    "/api/v1/scores/sensitivity",
    "/api/v1/scores/geographic-uncertainty",
    "/api/v1/scoring/methodology",
    "/api/v1/scoring/coverage/vasundhara",
    "/api/v1/real-estate/market-benchmarks",
    "/api/v1/real-estate/methodology",
    "/api/v1/real-estate/vasundhara/infrastructure-milestones",
    "/api/v1/sources",
]


def test_all_public_endpoints_security_headers_and_no_restricted_data():
    """Every public endpoint must return security headers and never expose restricted values."""
    for path in _PUBLIC_ENDPOINTS_FOR_VASUNDHARA:
        resp = client.get(path)
        assert resp.status_code == 200, f"Unexpected status {resp.status_code} for {path}"
        assert resp.headers.get("x-content-type-options") == "nosniff"
        assert resp.headers.get("x-frame-options") == "DENY"
        assert resp.headers.get("referrer-policy") == "strict-origin-when-cross-origin"

        body_lower = resp.text.lower()
        # Ensure no raw 99acres price observations or ML predictions leak
        assert "price_sqft" not in body_lower, f"Unexpected price_sqft field in {path}"
        assert "predicted_appreciation" not in body_lower
        assert "shap_values" not in body_lower
        assert "postgresql" not in body_lower


def test_restricted_sentinel_fixtures_blocked_at_backend_boundary():
    """Sentinel restricted records in DB must never leak through any public API endpoint."""
    sentinel_price_id = f"SENTINEL_99ACRES_{uuid.uuid4().hex[:8]}"
    sentinel_bench_name = f"SENTINEL_INTERNAL_BENCH_{uuid.uuid4().hex[:8]}"
    sentinel_infra_code = f"SENTINEL_INFRA_{uuid.uuid4().hex[:8]}"

    with SessionLocal() as session:
        loc = session.execute(
            select(Locality).where(Locality.locality_code == "vasundhara")
        ).scalar_one()
        ds_99 = session.execute(
            select(SourceDataset).where(SourceDataset.dataset_code == "99acres_asking_prices_v1")
        ).scalar_one()
        data_source = session.execute(select(DataSource).limit(1)).scalar_one()

        internal_ds = SourceDataset(
            source_id=data_source.id,
            dataset_code=f"sentinel_internal_{uuid.uuid4().hex[:8]}",
            name="Sentinel Internal Dataset",
            geographic_coverage="Ghaziabad",
            geographic_resolution="locality",
            publication_eligibility="internal_only",
            scoring_eligibility="ineligible",
            ml_eligibility="no",
        )
        session.add(internal_ds)
        session.flush()

        sentinel_price = PropertyPriceObservation(
            locality_id=loc.id,
            source_dataset_id=ds_99.id,
            observation_quarter="2099-Q1",
            price_per_sqft=987654.0,
            property_category="Flat/Apartment",
            area_basis="super_built_up",
            price_type="asking_price",
            original_record_id=sentinel_price_id,
            data_quality_status="valid",
            publication_eligibility="gated_pending_licensing",
        )
        sentinel_bench = MarketBenchmark(
            source_dataset_id=internal_ds.id,
            provider="SentinelInternal",
            index_name=sentinel_bench_name,
            geographic_area="Ghaziabad",
            geographic_resolution="city",
            index_type="test",
            base_year="2020",
            observation_quarter="2099-Q1",
            index_value=999.99,
            original_record_id=sentinel_bench_name,
        )
        sentinel_proj = InfrastructureProject(
            source_dataset_id=internal_ds.id,
            project_code=sentinel_infra_code,
            name="Sentinel Restricted Project",
            infrastructure_type="metro_extension",
            status="proposed",
        )
        session.add_all([sentinel_price, sentinel_bench, sentinel_proj])
        session.flush()

        sentinel_impact = ProjectLocalityImpact(
            project_id=sentinel_proj.id,
            locality_id=loc.id,
            impact_type="connectivity",
            distance_km=0.1,
            distance_method="straight_line_reference_point",
            impact_confidence="low",
            source_dataset_id=internal_ds.id,
        )
        session.add(sentinel_impact)
        session.commit()

    try:
        for path in _PUBLIC_ENDPOINTS_FOR_VASUNDHARA:
            text_body = client.get(path).text
            assert sentinel_price_id not in text_body, f"99acres sentinel leaked in {path}"
            assert "987654" not in text_body, f"99acres sentinel price leaked in {path}"
            assert sentinel_bench_name not in text_body, f"Internal benchmark sentinel leaked in {path}"
            assert sentinel_infra_code not in text_body, f"Internal infra sentinel leaked in {path}"
    finally:
        # Clean up sentinel rows
        with SessionLocal() as cleanup:
            cleanup.query(ProjectLocalityImpact).filter(
                ProjectLocalityImpact.project_id.in_(
                    select(InfrastructureProject.id).where(
                        InfrastructureProject.project_code == sentinel_infra_code
                    )
                )
            ).delete(synchronize_session=False)
            cleanup.query(InfrastructureProject).filter(
                InfrastructureProject.project_code == sentinel_infra_code
            ).delete(synchronize_session=False)
            cleanup.query(MarketBenchmark).filter(
                MarketBenchmark.index_name == sentinel_bench_name
            ).delete(synchronize_session=False)
            cleanup.query(PropertyPriceObservation).filter(
                PropertyPriceObservation.original_record_id == sentinel_price_id
            ).delete(synchronize_session=False)
            cleanup.query(SourceDataset).filter(
                SourceDataset.name == "Sentinel Internal Dataset"
            ).delete(synchronize_session=False)
            cleanup.commit()


def test_phase6_publication_track_enforcement():
    """Verify Track A public product boundaries across real-estate endpoints."""
    mb = client.get("/api/v1/real-estate/market-benchmarks").json()
    assert mb["publication_track"] == "Track A (Public Product)"
    assert mb["locality_asking_prices_exposed"] is False

    ms = client.get("/api/v1/real-estate/vasundhara/infrastructure-milestones").json()
    assert ms["publication_track"] == "Track A (Public Product)"

    pp = client.get("/api/v1/localities/vasundhara/property-prices").json()
    assert pp["locality_prices_status"] == "SOURCE_NOT_CLEARED"
    assert pp["eligible_locality_observations"] == []


def test_sql_injection_and_malformed_input_handling():
    """SQL injection and out-of-bounds query parameters must be safely rejected."""
    sqli_payloads = [
        "vasundhara' OR '1'='1",
        "vasundhara; DROP TABLE localities;--",
        "../../etc/passwd",
    ]
    for payload in sqli_payloads:
        resp = client.get(f"/api/v1/localities/{payload}")
        assert resp.status_code in (400, 404)
        assert "traceback" not in resp.text.lower()
        assert "select " not in resp.text.lower()

    assert client.get("/api/v1/localities/vasundhara/aqi?limit=9999").status_code == 422
    assert client.get("/api/v1/localities/vasundhara/aqi?offset=-1").status_code == 422
    assert client.get("/api/v1/localities/vasundhara/schools?radius_km=500").status_code == 422
    assert client.get("/api/v1/localities/vasundhara/crime?year=1800").status_code == 422


def test_unauthorized_internal_routes_not_exposed():
    """Internal or deferred routes must return 404."""
    for path in [
        "/api/v1/admin",
        "/api/v1/internal",
        "/api/v1/real-estate/vasundhara/growth-outlook",
        "/api/v1/real-estate/vasundhara/historical",
        "/api/v1/ml/predictions",
    ]:
        assert client.get(path).status_code == 404


def test_request_size_limit_enforced():
    """Oversized request bodies must be rejected with 413."""
    oversized = "x" * (settings.max_request_body_bytes + 100)
    resp = client.post(
        "/api/v1/health",
        content=oversized,
        headers={"Content-Type": "application/json"},
    )
    assert resp.status_code == 413
    assert resp.json()["error"]["code"] == "PAYLOAD_TOO_LARGE"


def test_rate_limiting_enforced():
    """Basic per-IP sliding window rate limiter returns 429 when exceeded."""
    original_rpm = settings.rate_limit_requests_per_minute
    _RATE_LIMIT_BUCKETS.clear()
    settings.rate_limit_requests_per_minute = 3
    try:
        assert client.get("/api/v1/health").status_code == 200
        assert client.get("/api/v1/health").status_code == 200
        assert client.get("/api/v1/health").status_code == 200
        limited = client.get("/api/v1/health")
        assert limited.status_code == 429
        assert limited.headers.get("retry-after") == "60"
        assert limited.json()["error"]["code"] == "RATE_LIMIT_EXCEEDED"
    finally:
        settings.rate_limit_requests_per_minute = original_rpm
        _RATE_LIMIT_BUCKETS.clear()


def test_production_config_rejects_empty_password_or_wildcard_cors():
    """Production settings must fail fast on insecure defaults."""
    import pytest

    prod_bad_pw = Settings(APP_ENV="production", POSTGRES_PASSWORD="", DATABASE_URL="")
    with pytest.raises(ValueError, match="POSTGRES_PASSWORD"):
        prod_bad_pw.validate_runtime_security()

    prod_bad_cors = Settings(
        APP_ENV="production",
        POSTGRES_PASSWORD="strong-secret-value",
        DATABASE_URL="",
        FRONTEND_ORIGIN="*",
    )
    with pytest.raises(ValueError, match="CORS"):
        prod_bad_cors.validate_runtime_security()

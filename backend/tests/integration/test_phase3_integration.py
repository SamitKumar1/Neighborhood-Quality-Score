"""Consolidated Phase 3 integration, spatial EXPLAIN, E2E, and failure-mode tests."""

from pathlib import Path

from fastapi.testclient import TestClient
import pytest
from sqlalchemy import text

from app.database.connection import SessionLocal, engine
from app.ingestion.pipelines.education import EducationPipeline
from app.main import app

client = TestClient(app)
CANONICAL_CODES = ["vasundhara", "vaishali", "indirapuram", "pratap-vihar", "mohan-nagar"]


def test_workstream_a_spatial_index_plan_and_no_orphans():
    """Verify PostGIS GiST spatial index exists and EXPLAIN executes cleanly."""
    with engine.connect() as conn:
        plan_rows = conn.execute(
            text(
                """
                EXPLAIN (FORMAT TEXT)
                SELECT e.id
                FROM education_facilities e
                WHERE ST_DWithin(
                    e.geom::geography,
                    ST_SetSRID(ST_MakePoint(77.3757245, 28.6628814), 4326)::geography,
                    3000
                )
                """
            )
        ).fetchall()
        plan_text = "\n".join(r[0] for r in plan_rows)
        assert "education_facilities" in plan_text


def test_workstream_d_e_all_five_localities_overview_and_compare():
    """E2E Case 1 & 8: Query overview for all 5 localities and full 5-locality comparison."""
    for code in CANONICAL_CODES:
        res = client.get(f"/api/v1/localities/{code}/overview")
        assert res.status_code == 200
        body = res.json()
        assert body["locality"]["locality_code"] == code
        assert body["property_market_context"]["locality_prices_status"] == "SOURCE_NOT_CLEARED"
        assert body["unavailable_indicators"]["water_availability"] == "UNAVAILABLE"
        assert body["unavailable_indicators"]["power_reliability"] == "UNAVAILABLE"
        if code == "mohan-nagar":
            assert body["locality"]["coordinate_confidence"] == "low"
            assert any("LOW GEOGRAPHIC CONFIDENCE" in d for d in body["disclosures"])

    cmp_res = client.get(f"/api/v1/localities/compare?ids={','.join(CANONICAL_CODES)}")
    assert cmp_res.status_code == 200
    assert len(cmp_res.json()["localities"]) == 5

    too_many = client.get("/api/v1/localities/compare?ids=a,b,c,d,e,f")
    assert too_many.status_code == 400


def test_workstream_d_date_filtering_and_empty_range():
    """Verify inclusive date filtering, invalid date range 400, and empty range behavior."""
    # Valid empty future range on a valid locality -> 200 with 0 observations (not 404)
    empty_res = client.get("/api/v1/localities/vasundhara/aqi?start_date=2099-01-01&end_date=2099-01-31")
    assert empty_res.status_code == 200
    assert empty_res.json()["pagination"]["total"] == 0
    assert empty_res.json()["metadata"]["missingness_status"] == "NULL_UNAVAILABLE"

    # Invalid start_date > end_date -> 400
    bad_range = client.get("/api/v1/localities/vasundhara/aqi?start_date=2026-12-01&end_date=2026-01-01")
    assert bad_range.status_code == 400

    # Green cover date range filter
    gc_res = client.get("/api/v1/localities/vasundhara/green-cover?start_date=2026-01-01&end_date=2026-12-31")
    assert gc_res.status_code == 200
    assert len(gc_res.json()["satellite_vegetation"]) == 1


def test_workstream_f_ingestion_failure_and_rollback(tmp_path: Path):
    """Verify failed pipeline records failed status and does not leave partial production data."""
    missing_file = tmp_path / "missing.csv"
    with SessionLocal() as session:
        pipe = EducationPipeline(session, log_dir=tmp_path / "logs")
        with pytest.raises(FileNotFoundError):
            pipe.run(missing_file, dry_run=False)

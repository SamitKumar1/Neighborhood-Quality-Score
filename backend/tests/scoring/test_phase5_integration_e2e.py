"""End-to-end DB persistence, versioning, API integrity, and non-leakage tests for Task 5.6."""

from datetime import date

from fastapi.testclient import TestClient
from sqlalchemy import select

from app.database.connection import SessionLocal
from app.main import app
from app.models.core import Locality
from app.models.scoring import ScoreSnapshot
from app.scoring.engine import CurrentQualityScoringEngine

client = TestClient(app)


def test_persisted_current_and_future_snapshots_preserve_versions():
    """Verify v0.1-frozen snapshots exist for all 5 localities & new versions don't overwrite old ones."""
    with SessionLocal() as s:
        v1_rows = s.execute(
            select(ScoreSnapshot).where(ScoreSnapshot.methodology_version == "v0.1-frozen")
        ).scalars().all()
        assert len(v1_rows) == 10  # 5 current_quality + 5 future_infrastructure
        cur_rows = [r for r in v1_rows if r.score_domain == "current_quality"]
        fut_rows = [r for r in v1_rows if r.score_domain == "future_infrastructure"]
        assert len(cur_rows) == 5
        assert len(fut_rows) == 5
        for r in cur_rows:
            assert r.overall_score is not None
            assert r.sensitivity_min is not None
            assert r.sensitivity_max is not None
            assert r.domain_contributions is not None
            assert r.coverage_details is not None
        for r in fut_rows:
            assert r.overall_score is None
            assert r.publication_state == "CATEGORICAL_EVIDENCE_SUMMARY_ONLY"
            assert r.categorical_assessment is not None

        # Simulate persisting a separate methodology version inside an isolated rollback transaction
        loc = s.execute(select(Locality).where(Locality.locality_code == "vasundhara")).scalar_one()
        engine = CurrentQualityScoringEngine()
        res = engine.evaluate_locality(s, "vasundhara")
        res_v2 = res.model_copy(update={"methodology_version": "v0.2-test-nonoverwrite"})
        engine.persist_snapshot(s, res_v2)

        both = s.execute(
            select(ScoreSnapshot).where(
                ScoreSnapshot.locality_id == loc.id,
                ScoreSnapshot.score_domain == "current_quality",
            )
        ).scalars().all()
        versions = {r.methodology_version for r in both}
        assert {"v0.1-frozen", "v0.2-test-nonoverwrite"}.issubset(versions)
        s.rollback()


def test_task56_fastapi_scoring_and_methodology_endpoints():
    # 1. Methodology endpoint
    meth = client.get("/api/v1/scoring/methodology")
    assert meth.status_code == 200
    m_body = meth.json()
    assert m_body["methodology_version"] == "v0.1-frozen"
    assert m_body["weight_label"] == "V1 survey/literature-informed weights"

    for code in ("vasundhara", "vaishali", "indirapuram", "pratap-vihar", "mohan-nagar"):
        # 2. Current Quality score endpoint
        cq = client.get(f"/api/v1/scores/current-quality/{code}")
        assert cq.status_code == 200
        cq_body = cq.json()
        assert cq_body["methodology_version"] == "v0.1-frozen"
        assert cq_body["central_score"] is not None
        assert cq_body["sensitivity_min"] <= cq_body["central_score"] <= cq_body["sensitivity_max"]
        assert "99acres" not in str(cq_body).lower() or "restricted" in str(cq_body).lower()
        assert "Water availability and power reliability are not included" in cq_body["explanation"]["mandatory_scope_disclosure"]

        # 3. Breakdown endpoint
        bd = client.get(f"/api/v1/scores/current-quality/{code}/breakdown")
        assert bd.status_code == 200
        bd_body = bd.json()
        assert len(bd_body["domain_contributions"]) == 5
        assert len(bd_body["indicator_contributions"]) == 7

        # 4. History endpoint
        hist = client.get(f"/api/v1/scores/current-quality/{code}/history")
        assert hist.status_code == 200
        h_body = hist.json()
        assert h_body["count"] >= 2
        assert any(s["score_domain"] == "current_quality" for s in h_body["snapshots"])
        assert any(s["score_domain"] == "future_infrastructure" for s in h_body["snapshots"])

        # 5. Coverage endpoint
        cov = client.get(f"/api/v1/scoring/coverage/{code}")
        assert cov.status_code == 200
        assert cov.json()["coverage"]["available_domain_count"] == 5

        # 6. Future Infrastructure endpoint
        fut = client.get(f"/api/v1/scores/future-infrastructure/{code}")
        assert fut.status_code == 200
        f_body = fut.json()
        assert f_body["assessment_type"] == "categorical"
        assert f_body["numerical_score"] is None
        assert f_body["numerical_score_suppressed"] is True
        assert f_body["data_sufficiency_gate"]["gate_passed"] is False
        assert f_body["project_inventory_coverage"]["total_unique_future_projects"] == 2

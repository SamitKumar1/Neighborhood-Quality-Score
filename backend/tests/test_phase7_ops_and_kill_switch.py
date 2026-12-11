"""Phase 7 Task 7.3 — Runtime Kill Switch, Changelog, Issue Reporting & Readiness Tests."""

from fastapi.testclient import TestClient
from sqlalchemy import delete

from app.database.connection import SessionLocal
from app.main import app
from app.models.ops import DataIssueReport, PublicationOverride
from app.services.scoring_service import ScoringService

client = TestClient(app)


def test_readiness_endpoint():
    resp = client.get("/api/v1/health/ready")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ready", "database": "connected"}


def test_changelog_endpoint_returns_v01_frozen():
    resp = client.get("/api/v1/changelog")
    assert resp.status_code == 200
    body = resp.json()
    assert body["count"] >= 1
    versions = {e["version_id"] for e in body["entries"]}
    assert "v0.1-frozen" in versions


def test_issue_reporting_anonymous_and_withholds_optional_contact():
    payload = {
        "affected_target": "Vasundhara",
        "issue_category": "data_accuracy",
        "description": "Test issue report verifying anonymous submission and contact privacy.",
        "optional_contact": "private-test-email@example.com",
    }
    post_resp = client.post("/api/v1/issues", json=payload)
    assert post_resp.status_code == 201
    issue_code = post_resp.json()["issue_code"]

    try:
        list_resp = client.get("/api/v1/issues")
        assert list_resp.status_code == 200
        assert "private-test-email@example.com" not in list_resp.text
        codes = {i["issue_code"] for i in list_resp.json()["issues"]}
        assert issue_code in codes
    finally:
        with SessionLocal() as session:
            session.execute(delete(DataIssueReport).where(DataIssueReport.issue_code == issue_code))
            session.commit()


def test_runtime_kill_switch_suppresses_locality_score_without_redeploy():
    """Suppressing a locality score via DB override must suppress it without zero-imputation."""
    with SessionLocal() as session:
        session.add(
            PublicationOverride(
                target_type="locality_score",
                target_code="vaishali",
                is_suppressed=True,
                reason="Task 7.3 kill-switch verification",
                suppressed_by="pytest",
            )
        )
        session.commit()
    ScoringService.clear_caches()

    try:
        single = client.get("/api/v1/scores/current-quality/vaishali").json()
        assert single["publication_state"] == "SCORE_SUPPRESSED"
        assert single["central_score"] is None
        assert single["sensitivity_min"] is None
        assert single["sensitivity_max"] is None
        assert single["suppression"]["score_suppressed"] is True

        all_scores = client.get("/api/v1/scores/current").json()
        vaishali_row = next(r for r in all_scores if r["locality_code"] == "vaishali")
        assert vaishali_row["publication_state"] == "SCORE_SUPPRESSED"
        assert vaishali_row["central_score"] is None
    finally:
        with SessionLocal() as session:
            session.execute(
                delete(PublicationOverride).where(
                    PublicationOverride.target_type == "locality_score",
                    PublicationOverride.target_code == "vaishali",
                    PublicationOverride.suppressed_by == "pytest",
                )
            )
            session.commit()
        ScoringService.clear_caches()


def test_runtime_kill_switch_suppresses_dataset_without_redeploy():
    """Suppressing a dataset via DB override must block it from market-benchmarks."""
    with SessionLocal() as session:
        session.add(
            PublicationOverride(
                target_type="dataset",
                target_code="nhb_residex_ghaziabad_v1",
                is_suppressed=True,
                reason="Task 7.3 dataset kill-switch verification",
                suppressed_by="pytest",
            )
        )
        session.commit()

    try:
        resp = client.get("/api/v1/real-estate/market-benchmarks").json()
        codes = {b["source_dataset_code"] for b in resp["market_benchmarks"]}
        assert "nhb_residex_ghaziabad_v1" not in codes
    finally:
        with SessionLocal() as session:
            session.execute(
                delete(PublicationOverride).where(
                    PublicationOverride.target_type == "dataset",
                    PublicationOverride.target_code == "nhb_residex_ghaziabad_v1",
                    PublicationOverride.suppressed_by == "pytest",
                )
            )
            session.commit()

"""Automated tests for Task 5.4 Future Infrastructure Data-Sufficiency Gate & Categorical Summaries."""

from fastapi.testclient import TestClient

from app.database.connection import SessionLocal
from app.main import app
from app.scoring.future_infrastructure import (
    FutureInfrastructureAssessor,
    FutureProjectInventorySummary,
)

client = TestClient(app)


def test_future_infrastructure_inventory_and_gate_fail():
    with SessionLocal() as s:
        report = FutureInfrastructureAssessor.assess_all(s)

    inv = report.inventory
    # INFRA-01..07 operational must be excluded; only INFRA-08 & INFRA-09 remain
    assert inv.total_records_in_table == 9
    assert inv.operational_excluded_count == 7
    assert inv.operational_project_codes == [f"INFRA-0{i}" for i in range(1, 8)]
    assert inv.total_unique_future_projects == 2
    assert inv.duplicate_or_overlapping_records_removed == 0
    assert inv.proposed_projects == 2
    assert inv.approved_projects == 0
    assert inv.under_construction_projects == 0
    assert inv.valid_project_geometries == 0
    assert inv.valid_distance_backed_locality_associations == 0
    assert inv.total_raw_locality_association_rows == 10
    assert all(cnt == 0 for cnt in inv.eligible_projects_per_locality.values())

    # Sufficiency gate must fail -> no numerical score allowed
    gate = report.gate
    assert gate.min_unique_future_projects_required == 10
    assert gate.min_eligible_associations_per_locality_required == 2
    assert gate.gate_passed is False
    assert gate.numerical_score_allowed is False
    assert gate.assessment_mode == "CATEGORICAL_EVIDENCE_SUMMARY_ONLY"
    assert len(gate.failure_reasons) == 3

    # Every locality gets categorical summary and suppressed numerical score
    assert len(report.localities) == 5
    for loc in report.localities:
        assert loc.numerical_score is None
        assert loc.numerical_score_suppressed is True
        assert loc.categorical_status == (
            "Verified project associated with locality through documented corridor or geographic relationship (DPR/distance pending)"
        )
        assert "Insufficient project evidence to assess numerically" in loc.secondary_categories
        assert loc.associated_project_count == 2
        assert {p.project_code for p in loc.projects} == {"INFRA-08", "INFRA-09"}
        for p in loc.projects:
            assert p.project_status == "proposed"
            assert p.distance_km is None
            assert p.has_verified_geometry is False
            assert p.source_url
            assert p.verification_date is not None
            assert "does not guarantee" in p.connectivity_and_benefit_disclaimer.lower()


def test_gate_counter_passes_only_with_10_projects_geometry_and_2_per_locality_but_still_requires_auth():
    synthetic_inv = FutureProjectInventorySummary(
        total_records_in_table=17,
        operational_excluded_count=7,
        operational_project_codes=[f"INFRA-0{i}" for i in range(1, 8)],
        total_unique_future_projects=10,
        duplicate_or_overlapping_records_removed=0,
        verified_future_projects=10,
        approved_projects=4,
        under_construction_projects=3,
        proposed_projects=3,
        unverified_projects=0,
        valid_project_geometries=10,
        valid_distance_backed_locality_associations=15,
        total_raw_locality_association_rows=15,
        eligible_projects_per_locality={
            "Vasundhara": 3,
            "Vaishali": 3,
            "Indirapuram": 3,
            "Pratap Vihar": 3,
            "Mohan Nagar": 3,
        },
        source_verification_coverage_pct=100.0,
    )
    gate = FutureInfrastructureAssessor.evaluate_gate(synthetic_inv)
    assert gate.gate_passed is True
    assert gate.assessment_mode == "ELIGIBLE_FOR_METHODOLOGY_REVIEW"
    # Even when count gate passes, numeric scoring still awaits separate methodology authorization
    assert gate.numerical_score_allowed is False


def test_future_infrastructure_assessment_api_endpoints():
    res_all = client.get("/api/v1/scores/future")
    assert res_all.status_code == 200
    body = res_all.json()
    assert body["gate"]["gate_passed"] is False
    assert body["gate"]["numerical_score_allowed"] is False
    assert body["inventory"]["total_unique_future_projects"] == 2
    assert len(body["localities"]) == 5

    res_one = client.get("/api/v1/localities/mohan-nagar/future-assessment")
    assert res_one.status_code == 200
    one = res_one.json()
    assert one["numerical_score"] is None
    assert one["numerical_score_suppressed"] is True
    assert one["coordinate_confidence"] == "low"
    assert any("proxy" in d.lower() for d in one["disclosures"])

    missing = client.get("/api/v1/localities/not-a-locality/future-assessment")
    assert missing.status_code == 404

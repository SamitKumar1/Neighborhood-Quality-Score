"""Phase 8 Task 8.5 — Original-Five Golden Regression & Fixed Normalization Anchor Tests."""

import json
from datetime import date

from sqlalchemy import select

from app.database.connection import SessionLocal
from app.models.core import Locality
from app.models.scoring import ScoreSnapshot
from app.scoring.config_loader import load_scoring_spec
from app.scoring.engine import CurrentQualityScoringEngine

ORIGINAL_FIVE = ("vasundhara", "vaishali", "indirapuram", "pratap-vihar", "mohan-nagar")
FROZEN_AS_OF_DATE = date(2026, 12, 1)


def _canonical_score_payload(result) -> str:
    """Deterministic canonical JSON for published score representation."""
    payload = {
        "locality_code": result.locality_code,
        "methodology_version": result.methodology_version,
        "publication_state": result.publication_state,
        "central_score": result.central_score,
        "central_score_exact": result.central_score_exact,
        "sensitivity_min": result.sensitivity_min,
        "sensitivity_max": result.sensitivity_max,
        "score_tier": result.score_tier,
        "domains": [
            {
                "domain_id": d.domain_id,
                "available": d.available,
                "raw_score": d.raw_score,
                "effective_weight": d.effective_weight,
                "weighted_contribution": d.weighted_contribution,
                "indicators": [
                    {
                        "indicator_id": i.indicator_id,
                        "available": i.available,
                        "raw_measurement": i.raw_measurement,
                        "normalized_value": i.normalized_value,
                        "effective_weight": i.effective_weight,
                    }
                    for i in sorted(d.indicators, key=lambda x: x.indicator_id)
                ],
            }
            for d in sorted(result.domains, key=lambda x: x.domain_id)
        ],
    }
    return json.dumps(payload, sort_keys=True, separators=(",", ":"))


def test_original_five_golden_regression_against_persisted_v01_frozen_snapshots():
    """Original 5 localities must match persisted v0.1-frozen snapshots and remain deterministic."""
    engine = CurrentQualityScoringEngine()

    with SessionLocal() as session:
        for code in ORIGINAL_FIVE:
            loc = session.execute(
                select(Locality).where(Locality.locality_code == code)
            ).scalar_one()
            snap = session.execute(
                select(ScoreSnapshot).where(
                    ScoreSnapshot.locality_id == loc.id,
                    ScoreSnapshot.score_domain == "current_quality",
                    ScoreSnapshot.methodology_version == "v0.1-frozen",
                )
            ).scalar_one()

            live = engine.evaluate_locality(session, code, score_as_of_date=FROZEN_AS_OF_DATE)
            assert live is not None
            assert live.methodology_version == "v0.1-frozen"
            assert live.publication_state == snap.publication_state
            assert live.central_score == round(float(snap.overall_score))
            assert live.sensitivity_min == float(snap.sensitivity_min)
            assert live.sensitivity_max == float(snap.sensitivity_max)

            # Byte-identical canonical serialization across repeated runs
            live_repeat = engine.evaluate_locality(session, code, score_as_of_date=FROZEN_AS_OF_DATE)
            assert _canonical_score_payload(live) == _canonical_score_payload(live_repeat)


def test_normalization_anchors_are_fixed_methodology_parameters():
    """Phase 5 normalization anchors must come from frozen config, never recomputed from locality cohorts."""
    spec = load_scoring_spec()
    assert spec.methodology_version == "v0.1-frozen"
    # Verify key fixed normalization anchors remain untouched
    grn_norm = spec.indicators["IND-GRN-01"].normalization
    trn_norm = spec.indicators["IND-TRN-01"].normalization
    assert grn_norm["min_pct"] == 0.0
    assert grn_norm["max_pct"] == 60.0
    assert trn_norm["d0_km"] == 1.5
    assert trn_norm["r_max_km"] == 10.0
    assert trn_norm["A50"] == 1.5

    # Evaluating 1 locality vs all 5 localities produces identical normalized values
    engine = CurrentQualityScoringEngine(spec=spec)
    with SessionLocal() as session:
        single = engine.evaluate_locality(session, "vasundhara", score_as_of_date=FROZEN_AS_OF_DATE)
        all_five = engine.evaluate_all_localities(session, score_as_of_date=FROZEN_AS_OF_DATE)
        vas_from_all = next(r for r in all_five if r.locality_code == "vasundhara")
        assert _canonical_score_payload(single) == _canonical_score_payload(vas_from_all)

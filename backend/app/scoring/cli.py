"""CLI runner to evaluate V0.1 Current Neighbourhood Quality scores across all 5 localities."""

import argparse
import json

from app.database.connection import SessionLocal
from app.scoring.engine import CurrentQualityScoringEngine
from app.scoring.future_infrastructure import FutureInfrastructureAssessor


def main() -> None:
    parser = argparse.ArgumentParser(description="Run V0.1 Current Quality & Future Infrastructure assessments.")
    parser.add_argument("--persist", action="store_true", help="Persist score_snapshots and score_components to DB.")
    parser.add_argument("--json", action="store_true", help="Print full JSON output.")
    args = parser.parse_args()

    engine = CurrentQualityScoringEngine()
    with SessionLocal() as session:
        results = engine.evaluate_all_localities(session)
        fut_report = FutureInfrastructureAssessor.assess_all(session)
        if args.persist:
            for r in results:
                engine.persist_snapshot(session, r)
            FutureInfrastructureAssessor.persist_assessments(session, fut_report)
            session.commit()

    if args.json:
        print(json.dumps([r.model_dump(mode="json") for r in results], indent=2))
        return

    for r in results:
        print(
            f"{r.locality_name:13s} | state={r.publication_state:31s} | "
            f"score={r.central_score} [{r.sensitivity_min}-{r.sensitivity_max}] ({r.score_tier}) | "
            f"cov={r.coverage.available_domain_count}/{r.coverage.total_v1_domains} | "
            + " ".join(f"{d.domain_id}={d.raw_score}" for d in r.domains)
        )


if __name__ == "__main__":
    main()

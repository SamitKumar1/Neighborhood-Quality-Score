"""Operational CLI for runtime kill-switch overrides, changelog entries, and issue triage.

Usage examples:
  python -m app.ops_cli suppress --type locality_score --code mohan-nagar --reason "Pending verification"
  python -m app.ops_cli unsuppress --type locality_score --code mohan-nagar
  python -m app.ops_cli list-overrides
"""

import argparse
from datetime import date

from sqlalchemy import func, select

from app.database.connection import SessionLocal
from app.models.core import Locality
from app.models.indicators import AqiObservation, MarketBenchmark
from app.models.ops import DataChangelogEntry, DataIssueReport, PublicationOverride
from app.models.scoring import ScoreSnapshot
from app.services.scoring_service import ScoringService


def main() -> None:
    parser = argparse.ArgumentParser(description="NQS Phase 7 Operational CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    sup = sub.add_parser("suppress", help="Suppress a locality score, indicator, or dataset without redeploying")
    sup.add_argument("--type", required=True, choices=["locality_score", "indicator", "dataset"])
    sup.add_argument("--code", required=True, help="locality_code, indicator_id, or dataset_code")
    sup.add_argument("--locality", default=None, help="Optional locality_code scope for indicator overrides")
    sup.add_argument("--reason", required=True, help="Publicly visible suppression reason")
    sup.add_argument("--by", default="ops", help="Operator identifier")

    unsup = sub.add_parser("unsuppress", help="Lift an active suppression override")
    unsup.add_argument("--type", required=True, choices=["locality_score", "indicator", "dataset"])
    unsup.add_argument("--code", required=True)
    unsup.add_argument("--locality", default=None)

    sub.add_parser("list-overrides", help="List all publication overrides")

    chg = sub.add_parser("add-changelog", help="Record a new versioned changelog/errata entry")
    chg.add_argument("--version", required=True)
    chg.add_argument("--date", default=date.today().isoformat())
    chg.add_argument("--scope", required=True)
    chg.add_argument("--change-type", required=True)
    chg.add_argument("--description", required=True)
    chg.add_argument("--reason", required=True)

    iss = sub.add_parser("resolve-issue", help="Update status and resolution note on a data issue report")
    iss.add_argument("--code", required=True)
    iss.add_argument("--status", required=True, choices=["open", "investigating", "resolved", "wont_fix"])
    iss.add_argument("--note", required=True)

    sub.add_parser("check-quality", help="Run lightweight pre-publication data-quality checks")

    args = parser.parse_args()

    with SessionLocal() as session:
        if args.command == "suppress":
            existing = session.execute(
                select(PublicationOverride).where(
                    PublicationOverride.target_type == args.type,
                    PublicationOverride.target_code == args.code,
                    PublicationOverride.locality_code == args.locality,
                )
            ).scalar_one_or_none()
            if existing:
                existing.is_suppressed = True
                existing.reason = args.reason
                existing.suppressed_by = args.by
            else:
                session.add(
                    PublicationOverride(
                        target_type=args.type,
                        target_code=args.code,
                        locality_code=args.locality,
                        is_suppressed=True,
                        reason=args.reason,
                        suppressed_by=args.by,
                    )
                )
            session.commit()
            ScoringService.clear_caches()
            print(f"Suppressed {args.type}:{args.code} (locality={args.locality})")

        elif args.command == "unsuppress":
            rows = session.execute(
                select(PublicationOverride).where(
                    PublicationOverride.target_type == args.type,
                    PublicationOverride.target_code == args.code,
                    PublicationOverride.locality_code == args.locality,
                )
            ).scalars().all()
            for r in rows:
                r.is_suppressed = False
            session.commit()
            ScoringService.clear_caches()
            print(f"Unsuppressed {args.type}:{args.code} ({len(rows)} rows updated)")

        elif args.command == "list-overrides":
            for r in session.execute(select(PublicationOverride)).scalars().all():
                print(
                    f"{r.target_type} | {r.target_code} | locality={r.locality_code} | "
                    f"suppressed={r.is_suppressed} | {r.reason}"
                )

        elif args.command == "add-changelog":
            session.add(
                DataChangelogEntry(
                    version_id=args.version,
                    published_date=date.fromisoformat(args.date),
                    affected_scope=args.scope,
                    source_or_methodology_change=args.change_type,
                    change_description=args.description,
                    reason=args.reason,
                )
            )
            session.commit()
            print(f"Added changelog entry {args.version}")

        elif args.command == "resolve-issue":
            row = session.execute(
                select(DataIssueReport).where(DataIssueReport.issue_code == args.code)
            ).scalar_one_or_none()
            if not row:
                raise SystemExit(f"Issue {args.code} not found.")
            row.status = args.status
            row.resolution_note = args.note
            session.commit()
            print(f"Updated {args.code} -> {args.status}")

        elif args.command == "check-quality":
            loc_cnt = session.execute(select(func.count(Locality.id))).scalar_one()
            bad_coords = session.execute(
                select(func.count(Locality.id)).where(
                    (Locality.latitude < -90) | (Locality.latitude > 90) |
                    (Locality.longitude < -180) | (Locality.longitude > 180)
                )
            ).scalar_one()
            aqi_cnt = session.execute(select(func.count(AqiObservation.id))).scalar_one()
            snap_cnt = session.execute(select(func.count(ScoreSnapshot.id))).scalar_one()
            mb_cnt = session.execute(select(func.count(MarketBenchmark.id))).scalar_one()

            print(f"localities={loc_cnt} | bad_coords={bad_coords} | aqi_obs={aqi_cnt} | snapshots={snap_cnt} | benchmarks={mb_cnt}")
            if loc_cnt != 5 or bad_coords > 0 or aqi_cnt == 0 or snap_cnt == 0:
                raise SystemExit("FAILED: Pre-publication data-quality check detected an anomaly.")
            print("PASSED: All lightweight data-quality checks nominal.")


if __name__ == "__main__":
    main()

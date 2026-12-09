"""CLI for Phase 3 Task 3.5 geospatial processing and spatial validation."""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

from app.database.connection import SessionLocal
from app.geospatial.aqi import process_aqi_associations
from app.geospatial.core.queries import validate_spatial_integrity
from app.geospatial.facilities import process_facility_accessibility
from app.geospatial.green_cover import process_green_cover
from app.geospatial.transit import process_transit_proximity

REPO_ROOT = Path(__file__).resolve().parents[3]
LOG_DIR = REPO_ROOT / "backend" / "logs" / "geospatial"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="NQS Phase 3 Geospatial Processing CLI")
    parser.add_argument(
        "command",
        choices=["validate", "facilities", "green-cover", "transit", "aqi", "all"],
    )
    parser.add_argument("--no-persist", action="store_true", help="Compute without writing locality_accessibility")
    args = parser.parse_args(argv)
    persist = not args.no_persist

    with SessionLocal() as session:
        output: dict[str, object] = {}
        if args.command in ("validate", "all"):
            output["validation"] = validate_spatial_integrity(session)
        if args.command in ("facilities", "all"):
            output["facilities"] = process_facility_accessibility(session, persist=persist)
        if args.command in ("green-cover", "all"):
            output["green_cover"] = process_green_cover(session, persist=persist)
        if args.command in ("transit", "all"):
            output["transit"] = process_transit_proximity(session, persist=persist)
        if args.command in ("aqi", "all"):
            output["aqi"] = process_aqi_associations(session, persist=persist)
        session.commit()

    LOG_DIR.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out_file = LOG_DIR / f"geospatial_{args.command}_{ts}.json"
    out_file.write_text(json.dumps(output, indent=2), encoding="utf-8")
    print(json.dumps(output, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())

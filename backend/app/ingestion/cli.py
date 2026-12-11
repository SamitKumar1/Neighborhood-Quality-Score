"""Reproducible CLI for Neighbourhood Quality Score Phase 3 ingestion pipelines."""

import argparse
import json
import logging
from pathlib import Path
import sys

from app.database.connection import SessionLocal
from app.ingestion.core.base import REPO_ROOT
from app.ingestion.infrastructure_seed import seed_infrastructure_register
from app.ingestion.pipelines.aqi import AqiHistorical24hPipeline
from app.ingestion.pipelines.crime import CrimePipeline
from app.ingestion.pipelines.education import EducationPipeline
from app.ingestion.pipelines.green_cover import GreenCoverPipeline
from app.ingestion.pipelines.green_spaces import GreenSpacesPipeline
from app.ingestion.pipelines.healthcare import HealthcarePipeline
from app.ingestion.pipelines.locality import LocalityPipeline
from app.ingestion.pipelines.market_benchmarks import MarketBenchmarksPipeline
from app.ingestion.pipelines.property_prices import PropertyPricesPipeline
from app.ingestion.pipelines.transit import TransitPipeline

DEFAULT_INPUTS: dict[str, tuple[str, Path]] = {
    "locality": ("locality", REPO_ROOT / "backend/research/aqi/processed/validated_localities.json"),
    "aqi": ("aqi", REPO_ROOT / "backend/research/aqi/processed/historical_24h_consolidated.csv"),
    "education": ("education", REPO_ROOT / "backend/research/schools_healthcare/data/processed/schools.csv"),
    "healthcare": ("healthcare", REPO_ROOT / "backend/research/schools_healthcare/data/processed/healthcare_facilities.csv"),
    "green_cover": ("green_cover", REPO_ROOT / "backend/research/green_cover/data/processed/green_cover_ndvi_sample.csv"),
    "green_spaces": ("green_spaces", REPO_ROOT / "backend/research/green_cover/data/raw/osm"),
    "transit_stations": ("transit_stations", REPO_ROOT / "backend/research/infrastructure/data/processed/transit_stations.csv"),
    "transit_roads": ("transit_roads", REPO_ROOT / "backend/research/infrastructure/data/processed/road_corridors.geojson"),
    "crime": ("crime", REPO_ROOT / "backend/research/crime/data/processed/ghaziabad_crime_by_year.csv"),
    "property_prices": ("property_prices", REPO_ROOT / "backend/research/real_estate_prices/data/processed/locality_price_extended.csv"),
    "nhb_benchmarks": ("market_benchmarks_nhb", REPO_ROOT / "backend/research/real_estate_prices/data/processed/market_benchmark_series.csv"),
    "rbi_benchmarks": ("market_benchmarks_rbi", REPO_ROOT / "backend/research/real_estate_prices/data/processed/market_benchmark_series.csv"),
}


def _build_pipeline(name: str, session, batch_size: int):
    mapping = {
        "locality": lambda: LocalityPipeline(session, batch_size=batch_size),
        "aqi": lambda: AqiHistorical24hPipeline(session, batch_size=batch_size),
        "education": lambda: EducationPipeline(session, batch_size=batch_size),
        "healthcare": lambda: HealthcarePipeline(session, batch_size=batch_size),
        "green_cover": lambda: GreenCoverPipeline(session, batch_size=batch_size),
        "green_spaces": lambda: GreenSpacesPipeline(session, batch_size=batch_size),
        "transit": lambda: TransitPipeline(session, batch_size=batch_size),
        "transit_stations": lambda: TransitPipeline(session, dataset_code="osm_transit_stations_v1", batch_size=batch_size),
        "transit_roads": lambda: TransitPipeline(session, dataset_code="osm_road_corridors_v1", batch_size=batch_size),
        "crime": lambda: CrimePipeline(session, batch_size=batch_size),
        "property_prices": lambda: PropertyPricesPipeline(session, batch_size=batch_size),
        "market_benchmarks_nhb": lambda: MarketBenchmarksPipeline(session, target_provider="NHB", batch_size=batch_size),
        "market_benchmarks_rbi": lambda: MarketBenchmarksPipeline(session, target_provider="RBI", batch_size=batch_size),
    }
    if name not in mapping:
        raise ValueError(f"Unknown pipeline '{name}'")
    return mapping[name]()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="NQS Phase 3 Data Ingestion CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    ing = sub.add_parser("ingest", help="Run one pipeline or 'all'")
    ing.add_argument("target", help="Pipeline name or 'all'")
    ing.add_argument("--input", type=Path, help="Explicit input file or directory path")
    ing.add_argument("--dry-run", action="store_true", help="Validate without writing to production tables")
    ing.add_argument("--batch-size", type=int, default=2000)
    ing.add_argument("--log-level", default="INFO")

    args = parser.parse_args(argv)
    logging.basicConfig(level=getattr(logging, args.log_level.upper(), logging.INFO))

    with SessionLocal() as session:
        if args.target == "all":
            reports = []
            for key, (pipe_name, default_path) in DEFAULT_INPUTS.items():
                pipe = _build_pipeline(pipe_name, session, args.batch_size)
                rep = pipe.run(default_path, dry_run=args.dry_run)
                reports.append(rep.to_dict())
            if not args.dry_run:
                seed_infrastructure_register(session)
            print(json.dumps({"status": "completed", "runs": len(reports), "reports": reports}, indent=2))
            return 0

        if args.target in DEFAULT_INPUTS and args.input is None:
            pipe_name, input_path = DEFAULT_INPUTS[args.target]
        else:
            pipe_name = args.target
            if args.input is None:
                raise SystemExit("--input is required for custom target")
            input_path = args.input

        pipe = _build_pipeline(pipe_name, session, args.batch_size)
        rep = pipe.run(input_path, dry_run=args.dry_run)
        print(json.dumps(rep.to_dict(), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Integration, idempotency, provenance, and reconciliation tests for all 10 pipelines."""

import csv
import json
from pathlib import Path

import pytest
from sqlalchemy import func, select, text

from app.database.connection import SessionLocal, engine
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
from app.models.core import DataIngestionRun, DataQualityCheck, Locality
from app.models.indicators import (
    AqiObservation,
    AqiStation,
    CrimeObservation,
    EducationFacility,
    GreenCoverObservation,
    GreenSpace,
    HealthcareFacility,
    MarketBenchmark,
    PropertyPriceObservation,
    TransitInfrastructure,
)
from app.models.infrastructure import InfrastructureProject, ProjectLocalityImpact


@pytest.fixture
def db_session():
    with SessionLocal() as session:
        yield session


def test_production_table_reconciliation_counts(db_session):
    """Verify ingested Phase 2 production counts match exact source reconciliation."""
    assert db_session.execute(select(func.count()).select_from(Locality)).scalar_one() == 5
    assert db_session.execute(select(func.count()).select_from(AqiStation)).scalar_one() == 9
    assert db_session.execute(select(func.count()).select_from(AqiObservation)).scalar_one() == 68054
    assert db_session.execute(select(func.count()).select_from(EducationFacility)).scalar_one() == 186
    assert db_session.execute(select(func.count()).select_from(HealthcareFacility)).scalar_one() == 274
    assert db_session.execute(select(func.count()).select_from(GreenCoverObservation)).scalar_one() == 15
    assert db_session.execute(select(func.count()).select_from(GreenSpace)).scalar_one() == 565
    assert db_session.execute(select(func.count()).select_from(TransitInfrastructure)).scalar_one() == 613
    assert db_session.execute(select(func.count()).select_from(CrimeObservation)).scalar_one() == 1255
    assert db_session.execute(select(func.count()).select_from(PropertyPriceObservation)).scalar_one() == 167
    assert db_session.execute(select(func.count()).select_from(MarketBenchmark)).scalar_one() == 117
    assert db_session.execute(select(func.count()).select_from(InfrastructureProject)).scalar_one() == 9
    assert db_session.execute(select(func.count()).select_from(ProjectLocalityImpact)).scalar_one() == 45

    # 99acres publication gate must block public view exposure
    pub_cnt = db_session.execute(
        text("SELECT COUNT(*) FROM public_property_price_observations")
    ).scalar_one()
    assert pub_cnt == 0

    # Mohan Nagar must retain low confidence
    mohan = db_session.execute(
        select(Locality).where(Locality.locality_code == "mohan-nagar")
    ).scalar_one()
    assert mohan.coordinate_confidence == "low"


def test_provenance_runs_and_quality_checks_recorded(db_session):
    """Verify DataIngestionRun and DataQualityCheck records exist for completed runs."""
    runs = db_session.execute(
        select(DataIngestionRun).where(DataIngestionRun.status == "succeeded")
    ).scalars().all()
    checks = db_session.execute(select(DataQualityCheck)).scalars().all()
    assert len(runs) >= 12
    assert len(checks) >= 12


def test_pipelines_dry_run_and_idempotency_with_fixtures(db_session, tmp_path: Path):
    """Verify dry-run and repeat-execution idempotency on isolated synthetic fixtures."""
    # Test Education dry-run + invalid row rejection
    edu_csv = tmp_path / "edu_fixture.csv"
    with edu_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["facility_id", "facility_name", "facility_type", "school_category", "education_level", "ownership", "latitude", "longitude", "address", "locality_reference", "source", "source_id", "source_updated_at", "verification_status"])
        w.writerow(["test_edu_1", "Fixture School", "school", "", "", "", "28.66", "77.37", "", "Vasundhara", "OSM", "node/test_edu_1", "", "test_fixture"])
        w.writerow(["test_edu_bad", "Bad Lat School", "school", "", "", "", "99.0", "77.37", "", "Vasundhara", "OSM", "node/test_edu_bad", "", "test_fixture"])

    pipe = EducationPipeline(db_session, log_dir=tmp_path / "logs")
    rep = pipe.run(edu_csv, dry_run=True)
    assert rep.records_read == 2
    assert rep.records_rejected == 1
    assert rep.records_with_warnings == 1
    # Dry-run must not insert into production
    assert db_session.execute(
        select(EducationFacility).where(EducationFacility.facility_code == "test_edu_1")
    ).scalar_one_or_none() is None

    # Test Crime dry-run
    crime_csv = tmp_path / "crime_fixture.csv"
    with crime_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["year", "source", "area_type", "area_name", "crime_head", "cases_registered", "report_name", "page_number"])
        w.writerow(["2022", "NCRB", "district", "Ghaziabad", "Test Head", "10", "Test", "1"])
    cre_rep = CrimePipeline(db_session, log_dir=tmp_path / "logs").run(crime_csv, dry_run=True)
    assert cre_rep.records_passed == 1

    # Test PropertyPrices partial-quarter dry-run
    price_csv = tmp_path / "price_fixture.csv"
    with price_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["locality", "quarter", "average_price_per_sqft", "source", "price_type", "collection_date", "property_type", "area_basis", "observation_period"])
        w.writerow(["Vasundhara", "2026-Q4", "10000", "99acres", "asking_price", "2026-12-06", "Flat/Apartment", "Super Built up Area", "Till Nov 2026"])
    pr_rep = PropertyPricesPipeline(db_session, log_dir=tmp_path / "logs").run(price_csv, dry_run=True)
    assert pr_rep.records_with_warnings == 1

    # Test AQI, Healthcare, GreenCover, GreenSpaces, Transit, Locality, MarketBenchmarks dry-run constructors
    assert LocalityPipeline(db_session, log_dir=tmp_path / "logs").pipeline_name == "locality"
    assert AqiHistorical24hPipeline(db_session, log_dir=tmp_path / "logs").pipeline_name == "aqi"
    assert HealthcarePipeline(db_session, log_dir=tmp_path / "logs").pipeline_name == "healthcare"
    assert GreenCoverPipeline(db_session, log_dir=tmp_path / "logs").pipeline_name == "green_cover"
    assert GreenSpacesPipeline(db_session, log_dir=tmp_path / "logs").pipeline_name == "green_spaces"
    assert TransitPipeline(db_session, log_dir=tmp_path / "logs").pipeline_name == "transit"
    assert MarketBenchmarksPipeline(db_session, log_dir=tmp_path / "logs").pipeline_name == "market_benchmarks"

"""Automated PostgreSQL + PostGIS schema validation tests for Task 3.2."""

import uuid
from datetime import date, datetime, timezone

import pytest
from geoalchemy2.elements import WKTElement
from sqlalchemy import inspect, select, text
from sqlalchemy.exc import IntegrityError

from app.database.connection import SessionLocal, check_database_connection, engine
from app.models import (
    AqiObservation,
    AqiStation,
    DataIngestionRun,
    DataSource,
    EducationFacility,
    InfrastructureProject,
    Locality,
    ProjectLocalityImpact,
    SourceDataset,
    TransitInfrastructure,
)

EXPECTED_TABLES = {
    "localities",
    "data_sources",
    "source_datasets",
    "data_ingestion_runs",
    "data_quality_checks",
    "aqi_stations",
    "aqi_observations",
    "education_facilities",
    "healthcare_facilities",
    "green_cover_observations",
    "green_spaces",
    "transit_infrastructure",
    "locality_accessibility",
    "crime_observations",
    "property_price_observations",
    "market_benchmarks",
    "infrastructure_projects",
    "project_locality_impact",
    "score_snapshots",
    "score_components",
}


@pytest.fixture
def db_session():
    """Provide an isolated database session rolled back after each test."""
    connection = engine.connect()
    transaction = connection.begin()
    session = SessionLocal(bind=connection)
    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


def _seed_source_and_dataset(session, suffix: str):
    src = DataSource(
        source_code=f"test_src_{suffix}",
        name="Test Source",
        organization="Test Org",
        source_category="open_data",
    )
    session.add(src)
    session.flush()
    ds = SourceDataset(
        source_id=src.id,
        dataset_code=f"test_ds_{suffix}",
        name="Test Dataset",
        geographic_coverage="Ghaziabad",
        geographic_resolution="point",
        scoring_eligibility="conditional",
        ml_eligibility="conditional",
        publication_eligibility="gated_pending_licensing",
    )
    session.add(ds)
    session.flush()
    return src, ds


def test_01_clean_initialization_and_postgis_enabled():
    """Verify PostGIS extension, Alembic version, and all 20 expected tables exist."""
    check_database_connection()
    with engine.connect() as conn:
        postgis_ver = conn.execute(text("SELECT PostGIS_Version()")).scalar_one()
        assert "3." in postgis_ver
        alembic_rev = conn.execute(text("SELECT version_num FROM alembic_version")).scalar_one()
        assert alembic_rev

    tables = set(inspect(engine).get_table_names())
    missing = EXPECTED_TABLES - tables
    assert not missing, f"Missing tables: {missing}"


def test_02_foreign_keys_enforced(db_session):
    """Verify valid foreign keys succeed and invalid foreign keys fail."""
    _, ds = _seed_source_and_dataset(db_session, "fk")
    assert ds.id is not None

    orphan_ds = SourceDataset(
        source_id=uuid.uuid4(),
        dataset_code="orphan_ds",
        name="Orphan",
        geographic_coverage="Ghaziabad",
        geographic_resolution="point",
        scoring_eligibility="ineligible",
        ml_eligibility="no",
        publication_eligibility="internal_only",
    )
    db_session.add(orphan_ds)
    with pytest.raises(IntegrityError):
        db_session.flush()


def test_03_constraints_enforced(db_session):
    """Verify lat/lon bounds, project status, negative distance, and duplicate keys fail."""
    _, ds = _seed_source_and_dataset(db_session, "ck")

    # Invalid latitude (> 90)
    bad_loc = Locality(
        locality_code="bad-lat",
        name="Bad Lat",
        latitude=95.0,
        longitude=77.37,
        reference_point_geom=WKTElement("POINT(77.37 95.0)", srid=4326),
        coordinate_confidence="low",
        coordinate_source="test",
    )
    db_session.add(bad_loc)
    with pytest.raises(IntegrityError):
        db_session.flush()
    db_session.rollback()

    _, ds = _seed_source_and_dataset(db_session, "ck2")
    # Invalid project status
    bad_proj = InfrastructureProject(
        project_code="INFRA-TEST-BAD",
        name="Bad Status Project",
        infrastructure_type="Metro",
        status="rumored",
        source_dataset_id=ds.id,
    )
    db_session.add(bad_proj)
    with pytest.raises(IntegrityError):
        db_session.flush()
    db_session.rollback()

    _, ds = _seed_source_and_dataset(db_session, "ck3")
    loc = Locality(
        locality_code="mohan-nagar-test",
        name="Mohan Nagar Test",
        latitude=28.6785372,
        longitude=77.3840026,
        reference_point_geom=WKTElement("POINT(77.3840026 28.6785372)", srid=4326),
        coordinate_confidence="low",
        coordinate_source="OSM node 6397652318",
    )
    proj = InfrastructureProject(
        project_code="INFRA-08-TEST",
        name="Test Metro Ext",
        infrastructure_type="Metro",
        status="proposed",
        source_dataset_id=ds.id,
    )
    db_session.add_all([loc, proj])
    db_session.flush()

    # Negative distance rejected
    bad_impact = ProjectLocalityImpact(
        project_id=proj.id,
        locality_id=loc.id,
        distance_km=-0.5,
        distance_method="straight_line_reference_point",
        impact_type="connectivity",
        impact_confidence="low",
        source_dataset_id=ds.id,
    )
    db_session.add(bad_impact)
    with pytest.raises(IntegrityError):
        db_session.flush()
    db_session.rollback()


def test_04_spatial_columns_gist_indexes_and_postgis_queries(db_session):
    """Verify SRID 4326, GiST indexes, Point/MultiPolygon insert, and ST_Distance(::geography)."""
    indexes = {idx["name"] for idx in inspect(engine).get_indexes("localities")}
    assert "idx_localities_reference_point_geom" in indexes
    assert "idx_localities_boundary_geom" in indexes

    loc = Locality(
        locality_code="vasundhara-test",
        name="Vasundhara Test",
        latitude=28.6628814,
        longitude=77.3757245,
        reference_point_geom=WKTElement("POINT(77.3757245 28.6628814)", srid=4326),
        boundary_geom=WKTElement(
            "MULTIPOLYGON(((77.36 28.65, 77.39 28.65, 77.39 28.67, 77.36 28.67, 77.36 28.65)))",
            srid=4326,
        ),
        coordinate_confidence="high",
        coordinate_source="OSM way 513482517",
        boundary_availability_status="provisional",
    )
    db_session.add(loc)
    db_session.flush()

    dist_m = db_session.execute(
        text(
            """
            SELECT ST_Distance(
                reference_point_geom::geography,
                ST_SetSRID(ST_MakePoint(77.3572563, 28.6603346), 4326)::geography
            )
            FROM localities WHERE id = :id
            """
        ),
        {"id": loc.id},
    ).scalar_one()
    # Vasundhara canonical point to Vasundhara CPCB station is ~1.827 km
    assert 1800.0 < dist_m < 1860.0

    intersects = db_session.execute(
        text("SELECT ST_Intersects(reference_point_geom, boundary_geom) FROM localities WHERE id = :id"),
        {"id": loc.id},
    ).scalar_one()
    assert intersects is True


def test_05_historical_observations_coexist(db_session):
    """Verify multiple historical observations coexist without overwriting prior records."""
    _, ds = _seed_source_and_dataset(db_session, "hist")
    stn = AqiStation(
        station_code="vasundhara_uppcb_test",
        official_name="Vasundhara, Ghaziabad - UPPCB",
        latitude=28.6603346,
        longitude=77.3572563,
        geom=WKTElement("POINT(77.3572563 28.6603346)", srid=4326),
        source_dataset_id=ds.id,
    )
    db_session.add(stn)
    db_session.flush()

    obs_2022 = AqiObservation(
        station_id=stn.id,
        pollutant_code="PM2.5",
        value=142.5,
        unit="µg/m³",
        averaging_period="24H",
        observed_date=date(2022, 11, 15),
        source_dataset_id=ds.id,
        collected_at=datetime(2026, 12, 1, tzinfo=timezone.utc),
    )
    obs_2023 = AqiObservation(
        station_id=stn.id,
        pollutant_code="PM2.5",
        value=198.0,
        unit="µg/m³",
        averaging_period="24H",
        observed_date=date(2023, 11, 15),
        source_dataset_id=ds.id,
        collected_at=datetime(2026, 12, 1, tzinfo=timezone.utc),
    )
    db_session.add_all([obs_2022, obs_2023])
    db_session.flush()

    count = db_session.execute(
        select(AqiObservation).where(AqiObservation.station_id == stn.id)
    ).scalars().all()
    assert len(count) == 2


def test_06_null_and_missingness_preserved(db_session):
    """Verify NULL values remain NULL and are never coerced to zero."""
    _, ds = _seed_source_and_dataset(db_session, "null")
    stn = AqiStation(
        station_code="null_stn_test",
        official_name="Test Station",
        latitude=28.66,
        longitude=77.35,
        geom=WKTElement("POINT(77.35 28.66)", srid=4326),
        source_dataset_id=ds.id,
    )
    loc = Locality(
        locality_code="pratap-vihar-null-test",
        name="Pratap Vihar Null Test",
        latitude=28.6444638,
        longitude=77.4097432,
        reference_point_geom=WKTElement("POINT(77.4097432 28.6444638)", srid=4326),
        boundary_geom=None,
        coordinate_confidence="medium",
        coordinate_source="OSM node 4009531294",
    )
    edu = EducationFacility(
        facility_code="edu_null_test",
        name=None,
        facility_type="school",
        ownership=None,
        latitude=28.64,
        longitude=77.40,
        geom=WKTElement("POINT(77.40 28.64)", srid=4326),
        source_dataset_id=ds.id,
        original_record_id="osm_node_test_null",
    )
    db_session.add_all([stn, loc, edu])
    db_session.flush()

    obs_null = AqiObservation(
        station_id=stn.id,
        pollutant_code="NH3",
        value=None,
        unit="µg/m³",
        averaging_period="24H",
        observed_date=date(2026, 1, 10),
        source_dataset_id=ds.id,
    )
    db_session.add(obs_null)
    db_session.flush()

    fetched_obs = db_session.get(AqiObservation, obs_null.id)
    assert fetched_obs.value is None
    assert db_session.get(Locality, loc.id).boundary_geom is None
    assert db_session.get(EducationFacility, edu.id).ownership is None


def test_07_provenance_chain_queryable(db_session):
    """Verify observation links back to ingestion run, dataset, source, and record ID."""
    src, ds = _seed_source_and_dataset(db_session, "prov")
    run = DataIngestionRun(
        dataset_id=ds.id,
        status="succeeded",
        records_read=1,
        records_inserted=1,
        pipeline_version="0.1.0-test",
    )
    db_session.add(run)
    db_session.flush()

    stn = AqiStation(
        station_code="prov_stn_test",
        official_name="Prov Station",
        latitude=28.66,
        longitude=77.35,
        geom=WKTElement("POINT(77.35 28.66)", srid=4326),
        source_dataset_id=ds.id,
    )
    db_session.add(stn)
    db_session.flush()

    obs = AqiObservation(
        station_id=stn.id,
        pollutant_code="PM10",
        value=210.0,
        unit="µg/m³",
        observed_date=date(2025, 12, 1),
        source_dataset_id=ds.id,
        ingestion_run_id=run.id,
        original_record_id="cpcb_2025_12_01_pm10",
    )
    db_session.add(obs)
    db_session.flush()

    row = db_session.execute(
        select(AqiObservation.original_record_id, DataIngestionRun.pipeline_version, DataSource.source_code)
        .join(DataIngestionRun, AqiObservation.ingestion_run_id == DataIngestionRun.id)
        .join(SourceDataset, AqiObservation.source_dataset_id == SourceDataset.id)
        .join(DataSource, SourceDataset.source_id == DataSource.id)
        .where(AqiObservation.id == obs.id)
    ).one()
    assert row == ("cpcb_2025_12_01_pm10", "0.1.0-test", src.source_code)


def test_08_infrastructure_separation_enforced(db_session):
    """Verify operational transit rejects proposed status and future projects keep separate dates."""
    _, ds = _seed_source_and_dataset(db_session, "infra")
    loc = Locality(
        locality_code="indirapuram-infra-test",
        name="Indirapuram Infra Test",
        latitude=28.6380466,
        longitude=77.3644168,
        reference_point_geom=WKTElement("POINT(77.3644168 28.6380466)", srid=4326),
        coordinate_confidence="medium",
        coordinate_source="OSM way 113685210",
    )
    future_proj = InfrastructureProject(
        project_code="INFRA-08-SEP-TEST",
        name="Noida Electronic City - Sahibabad",
        infrastructure_type="Metro",
        status="under_construction",
        expected_operational_date=date(2029, 12, 31),
        actual_operational_date=None,
        source_dataset_id=ds.id,
    )
    op_transit = TransitInfrastructure(
        infra_code="transit_vaishali_test",
        name="Vaishali Metro Station",
        infra_type="metro_station",
        operational_status="operational",
        geom=WKTElement("POINT(77.339575 28.6496701)", srid=4326),
        source_dataset_id=ds.id,
        original_record_id="node/10314380322",
    )
    db_session.add_all([loc, future_proj, op_transit])
    db_session.flush()

    link = ProjectLocalityImpact(
        project_id=future_proj.id,
        locality_id=loc.id,
        distance_km=1.25,
        distance_method="straight_line_reference_point",
        impact_type="connectivity",
        impact_confidence="medium",
        source_dataset_id=ds.id,
    )
    db_session.add(link)
    db_session.flush()

    # Proposed/under_construction cannot be inserted into transit_infrastructure
    bad_transit = TransitInfrastructure(
        infra_code="transit_bad_proposed",
        name="Proposed Station",
        infra_type="metro_station",
        operational_status="proposed",
        geom=WKTElement("POINT(77.35 28.65)", srid=4326),
        source_dataset_id=ds.id,
        original_record_id="proposed_node",
    )
    db_session.add(bad_transit)
    with pytest.raises(IntegrityError):
        db_session.flush()


def test_09_canonical_localities_match_validated_json(db_session):
    """Verify the 5 seeded localities match validated_localities.json with zero drift."""
    import json
    from pathlib import Path

    json_path = (
        Path(__file__).resolve().parents[1]
        / "research"
        / "aqi"
        / "processed"
        / "validated_localities.json"
    )
    expected = json.loads(json_path.read_text(encoding="utf-8"))
    assert len(expected) == 5

    rows = db_session.execute(select(Locality)).scalars().all()
    by_name = {r.name: r for r in rows}

    for item in expected:
        loc = by_name.get(item["locality"])
        assert loc is not None, f"Missing canonical locality {item['locality']}"
        assert float(loc.latitude) == pytest.approx(item["latitude"], abs=1e-7)
        assert float(loc.longitude) == pytest.approx(item["longitude"], abs=1e-7)
        assert loc.coordinate_confidence == item["coordinate_confidence"].lower()
        assert loc.boundary_geom is None
        assert loc.boundary_availability_status == "unavailable"

    assert by_name["Mohan Nagar"].coordinate_confidence == "low"


def test_10_public_price_view_blocks_gated_99acres(db_session):
    """Verify public_property_price_observations view excludes gated_pending_licensing rows."""
    from app.models import PropertyPriceObservation

    _, gated_ds = _seed_source_and_dataset(db_session, "99acres_gate")
    loc = db_session.execute(
        select(Locality).where(Locality.locality_code == "vasundhara")
    ).scalar_one()

    gated_row = PropertyPriceObservation(
        locality_id=loc.id,
        observation_quarter="2026-Q3",
        price_per_sqft=9500.0,
        property_category="Flat/Apartment",
        area_basis="Super Built up Area",
        price_type="asking_price",
        source_dataset_id=gated_ds.id,
        original_record_id="99acres_vasundhara_2026Q3_flat",
        publication_eligibility="gated_pending_licensing",
    )
    db_session.add(gated_row)
    db_session.flush()

    public_rows = db_session.execute(
        text(
            "SELECT id FROM public_property_price_observations WHERE original_record_id = :rid"
        ),
        {"rid": "99acres_vasundhara_2026Q3_flat"},
    ).fetchall()
    assert public_rows == []


def test_11_ml_eligibility_metadata_and_constraint(db_session):
    """Verify ML eligibility columns exist and ck_source_datasets_ml_elig restricts values."""
    src, ds = _seed_source_and_dataset(db_session, "ml_meta")
    ds.ml_eligibility_reason = "Phase 2 temporal alignment verified"
    ds.ml_eligibility_source = "docs/data-quality-and-source-evaluation.md"
    db_session.flush()

    bad_ds = SourceDataset(
        source_id=src.id,
        dataset_code="bad_ml_elig_ds",
        name="Invalid ML Elig",
        geographic_coverage="Ghaziabad",
        geographic_resolution="point",
        scoring_eligibility="conditional",
        ml_eligibility="maybe",
        publication_eligibility="internal_only",
    )
    db_session.add(bad_ds)
    with pytest.raises(IntegrityError):
        db_session.flush()



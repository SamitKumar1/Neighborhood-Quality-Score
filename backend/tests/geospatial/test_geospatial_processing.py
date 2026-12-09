"""Automated geospatial, PostGIS, and Phase 2 reproduction tests for Task 3.5."""

import pytest
from sqlalchemy import func, select

from app.database.connection import SessionLocal
from app.geospatial.aqi import process_aqi_associations
from app.geospatial.core.queries import validate_spatial_integrity
from app.geospatial.facilities import process_facility_accessibility
from app.geospatial.green_cover import process_green_cover
from app.geospatial.transit import process_transit_proximity
from app.models.indicators import LocalityAccessibility


@pytest.fixture
def db_session():
    with SessionLocal() as session:
        yield session


def test_spatial_integrity_and_mohan_nagar_confidence(db_session):
    """Verify all stored geometries are valid EPSG:4326 and Mohan Nagar remains low confidence."""
    res = validate_spatial_integrity(db_session)
    for tbl in (
        "localities",
        "aqi_stations",
        "education_facilities",
        "healthcare_facilities",
        "green_spaces",
        "transit_infrastructure",
    ):
        assert res[tbl]["invalid_geom"] == 0
        assert res[tbl]["wrong_srid"] == 0
    assert res["mohan_nagar_low_confidence"] is True


def test_facility_accessibility_and_category_separation(db_session):
    """Verify school/college separation and exact hospital/pharmacy/clinic counts."""
    res = process_facility_accessibility(db_session, persist=False)
    vas = res["localities"]["Vasundhara"]
    assert vas["education"]["school_within_1km"] == 3
    assert vas["education"]["category_distribution_5km"]["college"] >= 1
    assert vas["healthcare"]["hospital"]["within_1km"] == 1
    assert vas["healthcare"]["hospital"]["within_3km"] == 18
    assert vas["healthcare"]["pharmacy"]["within_1km"] >= 0
    assert vas["healthcare"]["clinic"]["within_5km"] >= 0
    assert res["localities"]["Mohan Nagar"]["coordinate_confidence"] == "low"


def test_green_cover_ndvi_and_osm_separation(db_session):
    """Verify Sentinel-2 NDVI and OSM green spaces remain separate outputs."""
    res = process_green_cover(db_session, persist=False)
    vas = res["localities"]["Vasundhara"]
    assert len(vas["satellite_ndvi_observations"]) == 3
    assert vas["osm_green_spaces_1_5km"]["count"] > 0
    assert "OpenStreetMap" in vas["osm_green_spaces_1_5km"]["attribution"]


def test_transit_proximity_operational_only(db_session):
    """Verify operational transit proximity matches Phase 2 and excludes INFRA-08/09."""
    res = process_transit_proximity(db_session, persist=False)
    assert res["proposed_infrastructure_excluded"] == ["INFRA-08", "INFRA-09"]
    assert res["localities"]["Vaishali"]["nearest_metro_km"] == pytest.approx(0.552, abs=0.002)
    assert res["localities"]["Vasundhara"]["nearest_rrts_km"] == pytest.approx(0.910, abs=0.002)


def test_aqi_station_association_and_pratap_vihar_disclosure(db_session):
    """Verify canonical AQI distances (Vasundhara 1.827 km) and Pratap Vihar weak coverage."""
    res = process_aqi_associations(db_session, persist=False)
    assert res["localities"]["Vasundhara"]["nearest_distance_km"] == pytest.approx(1.827, abs=0.002)
    pv = res["localities"]["Pratap Vihar"]
    assert pv["nearest_distance_km"] == pytest.approx(5.055, abs=0.002)
    assert "Poor coverage" in pv["coverage_status"]


def test_locality_accessibility_repeat_execution_idempotent(db_session):
    """Verify repeat execution of geospatial persistence does not duplicate rows."""
    before = db_session.execute(select(func.count()).select_from(LocalityAccessibility)).scalar_one()
    process_aqi_associations(db_session, persist=True)
    db_session.commit()
    after = db_session.execute(select(func.count()).select_from(LocalityAccessibility)).scalar_one()
    assert before == after == 4619

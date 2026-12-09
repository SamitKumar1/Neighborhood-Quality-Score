"""Indicator-domain ORM models (AQI, Education, Healthcare, Green Cover, Transit, Crime, Prices)."""

import uuid
from datetime import date, datetime

from geoalchemy2 import Geometry
from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.database.connection import Base


class AqiStation(Base):
    """Physical CPCB/UPPCB ambient air quality monitoring station."""

    __tablename__ = "aqi_stations"
    __table_args__ = (
        CheckConstraint("latitude >= -90 AND latitude <= 90", name="ck_aqi_stations_lat_range"),
        CheckConstraint("longitude >= -180 AND longitude <= 180", name="ck_aqi_stations_lon_range"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    station_code: Mapped[str] = mapped_column(String(80), unique=True, nullable=False, index=True)
    official_name: Mapped[str] = mapped_column(String(200), nullable=False)
    location_name: Mapped[str | None] = mapped_column(String(160), nullable=True)
    latitude: Mapped[float] = mapped_column(Numeric(10, 7), nullable=False)
    longitude: Mapped[float] = mapped_column(Numeric(10, 7), nullable=False)
    geom: Mapped[object] = mapped_column(
        Geometry(geometry_type="POINT", srid=4326, spatial_index=True), nullable=False
    )
    monitoring_organization: Mapped[str | None] = mapped_column(String(120), nullable=True)
    source_dataset_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("source_datasets.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    station_metadata: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    first_observed_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    last_observed_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )


class AqiObservation(Base):
    """Historical or snapshot pollutant measurement per station, pollutant, and period."""

    __tablename__ = "aqi_observations"
    __table_args__ = (
        UniqueConstraint(
            "station_id",
            "pollutant_code",
            "observed_date",
            "averaging_period",
            "source_dataset_id",
            name="uq_aqi_obs_station_pollutant_date_dataset",
        ),
        CheckConstraint(
            "pollutant_code IN ('PM2.5', 'PM10', 'NO2', 'SO2', 'NH3', 'CO', 'O3', 'PB')",
            name="ck_aqi_obs_pollutant",
        ),
        CheckConstraint("value IS NULL OR value >= 0", name="ck_aqi_obs_value_nonneg"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    station_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("aqi_stations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    pollutant_code: Mapped[str] = mapped_column(String(24), nullable=False, index=True)
    value: Mapped[float | None] = mapped_column(Numeric(12, 4), nullable=True)
    unit: Mapped[str] = mapped_column(String(32), nullable=False)
    averaging_period: Mapped[str] = mapped_column(String(16), nullable=False, server_default="24H")
    observed_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    observed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    source_dataset_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("source_datasets.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    ingestion_run_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("data_ingestion_runs.id", ondelete="SET NULL"), nullable=True
    )
    original_record_id: Mapped[str | None] = mapped_column(String(160), nullable=True)
    collected_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    validation_status: Mapped[str] = mapped_column(
        String(32), nullable=False, server_default="verified"
    )
    processing_metadata: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class EducationFacility(Base):
    """Geocoded education facility (school, college, kindergarten, university)."""

    __tablename__ = "education_facilities"
    __table_args__ = (
        UniqueConstraint("source_dataset_id", "original_record_id", name="uq_edu_source_record"),
        CheckConstraint("latitude >= -90 AND latitude <= 90", name="ck_edu_lat_range"),
        CheckConstraint("longitude >= -180 AND longitude <= 180", name="ck_edu_lon_range"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    facility_code: Mapped[str] = mapped_column(String(120), unique=True, nullable=False, index=True)
    name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    facility_type: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    classification: Mapped[str | None] = mapped_column(String(64), nullable=True)
    education_level: Mapped[str | None] = mapped_column(String(64), nullable=True)
    ownership: Mapped[str | None] = mapped_column(String(64), nullable=True)
    address: Mapped[str | None] = mapped_column(Text, nullable=True)
    latitude: Mapped[float] = mapped_column(Numeric(10, 7), nullable=False)
    longitude: Mapped[float] = mapped_column(Numeric(10, 7), nullable=False)
    geom: Mapped[object] = mapped_column(
        Geometry(geometry_type="POINT", srid=4326, spatial_index=True), nullable=False
    )
    source_dataset_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("source_datasets.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    ingestion_run_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("data_ingestion_runs.id", ondelete="SET NULL"), nullable=True
    )
    original_record_id: Mapped[str] = mapped_column(String(160), nullable=False)
    collected_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    source_updated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    data_quality_status: Mapped[str] = mapped_column(
        String(32), nullable=False, server_default="verified"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class HealthcareFacility(Base):
    """Geocoded healthcare facility with distinct categories (never merged into generic hospital)."""

    __tablename__ = "healthcare_facilities"
    __table_args__ = (
        UniqueConstraint("source_dataset_id", "original_record_id", name="uq_hc_source_record"),
        CheckConstraint("latitude >= -90 AND latitude <= 90", name="ck_hc_lat_range"),
        CheckConstraint("longitude >= -180 AND longitude <= 180", name="ck_hc_lon_range"),
        CheckConstraint(
            "facility_category IN ('hospital', 'clinic', 'pharmacy', 'doctors', 'centre', 'dentist', 'diagnostic_laboratory', 'other')",
            name="ck_hc_category",
        ),
        CheckConstraint("capacity IS NULL OR capacity >= 0", name="ck_hc_capacity_nonneg"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    facility_code: Mapped[str] = mapped_column(String(120), unique=True, nullable=False, index=True)
    name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    facility_category: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    facility_subtype: Mapped[str | None] = mapped_column(String(64), nullable=True)
    ownership: Mapped[str | None] = mapped_column(String(64), nullable=True)
    speciality: Mapped[str | None] = mapped_column(Text, nullable=True)
    capacity: Mapped[int | None] = mapped_column(Integer, nullable=True)
    address: Mapped[str | None] = mapped_column(Text, nullable=True)
    latitude: Mapped[float] = mapped_column(Numeric(10, 7), nullable=False)
    longitude: Mapped[float] = mapped_column(Numeric(10, 7), nullable=False)
    geom: Mapped[object] = mapped_column(
        Geometry(geometry_type="POINT", srid=4326, spatial_index=True), nullable=False
    )
    source_dataset_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("source_datasets.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    ingestion_run_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("data_ingestion_runs.id", ondelete="SET NULL"), nullable=True
    )
    original_record_id: Mapped[str] = mapped_column(String(160), nullable=False)
    collected_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    source_updated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    data_quality_status: Mapped[str] = mapped_column(
        String(32), nullable=False, server_default="verified"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class GreenCoverObservation(Base):
    """Satellite-derived seasonal NDVI / land-cover metrics per locality buffer."""

    __tablename__ = "green_cover_observations"
    __table_args__ = (
        UniqueConstraint(
            "locality_id",
            "season_tag",
            "scene_id",
            "source_dataset_id",
            name="uq_green_obs_loc_season_scene_ds",
        ),
        CheckConstraint("buffer_km > 0", name="ck_green_obs_buffer_pos"),
        CheckConstraint(
            "cloud_pct IS NULL OR (cloud_pct >= 0 AND cloud_pct <= 100)",
            name="ck_green_obs_cloud_range",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    locality_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("localities.id", ondelete="CASCADE"), nullable=False, index=True
    )
    observation_period: Mapped[str] = mapped_column(String(64), nullable=False)
    season_tag: Mapped[str] = mapped_column(String(64), nullable=False)
    acquisition_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    buffer_km: Mapped[float] = mapped_column(Numeric(6, 2), nullable=False)
    mean_ndvi: Mapped[float | None] = mapped_column(Numeric(6, 4), nullable=True)
    median_ndvi: Mapped[float | None] = mapped_column(Numeric(6, 4), nullable=True)
    veg_pct_gt_0_20: Mapped[float | None] = mapped_column(Numeric(6, 2), nullable=True)
    dense_veg_pct_gt_0_30: Mapped[float | None] = mapped_column(Numeric(6, 2), nullable=True)
    satellite_product: Mapped[str] = mapped_column(String(80), nullable=False)
    scene_id: Mapped[str] = mapped_column(String(160), nullable=False)
    resolution_m: Mapped[float] = mapped_column(Numeric(6, 2), nullable=False)
    processing_baseline: Mapped[str | None] = mapped_column(String(32), nullable=True)
    cloud_pct: Mapped[float | None] = mapped_column(Numeric(5, 2), nullable=True)
    raster_reference: Mapped[str | None] = mapped_column(Text, nullable=True)
    analysis_buffer_geom: Mapped[object | None] = mapped_column(
        Geometry(geometry_type="POLYGON", srid=4326, spatial_index=True), nullable=True
    )
    source_dataset_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("source_datasets.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    ingestion_run_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("data_ingestion_runs.id", ondelete="SET NULL"), nullable=True
    )
    collected_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class GreenSpace(Base):
    """OSM park, garden, or public green-space vector geometry."""

    __tablename__ = "green_spaces"
    __table_args__ = (
        UniqueConstraint("source_dataset_id", "original_record_id", name="uq_green_space_src_rec"),
        CheckConstraint("area_sqm IS NULL OR area_sqm >= 0", name="ck_green_space_area_nonneg"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    space_code: Mapped[str] = mapped_column(String(120), unique=True, nullable=False, index=True)
    name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    green_space_category: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    geom: Mapped[object] = mapped_column(
        Geometry(geometry_type="GEOMETRY", srid=4326, spatial_index=True), nullable=False
    )
    area_sqm: Mapped[float | None] = mapped_column(Numeric(14, 2), nullable=True)
    source_dataset_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("source_datasets.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    ingestion_run_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("data_ingestion_runs.id", ondelete="SET NULL"), nullable=True
    )
    original_record_id: Mapped[str] = mapped_column(String(160), nullable=False)
    collected_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    attribution_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class TransitInfrastructure(Base):
    """Operational transit stations and road corridors used for Current Quality Score."""

    __tablename__ = "transit_infrastructure"
    __table_args__ = (
        UniqueConstraint("source_dataset_id", "original_record_id", name="uq_transit_src_rec"),
        CheckConstraint(
            "infra_type IN ('metro_station', 'rrts_station', 'metro_corridor', 'rrts_corridor', 'elevated_road', 'expressway', 'arterial_road')",
            name="ck_transit_infra_type",
        ),
        CheckConstraint(
            "operational_status IN ('operational', 'completed')",
            name="ck_transit_operational_only",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    infra_code: Mapped[str] = mapped_column(String(120), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    infra_type: Mapped[str] = mapped_column(String(48), nullable=False, index=True)
    network: Mapped[str | None] = mapped_column(String(80), nullable=True)
    line_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    operational_status: Mapped[str] = mapped_column(
        String(24), nullable=False, server_default="operational"
    )
    geom: Mapped[object] = mapped_column(
        Geometry(geometry_type="GEOMETRY", srid=4326, spatial_index=True), nullable=False
    )
    source_dataset_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("source_datasets.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    ingestion_run_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("data_ingestion_runs.id", ondelete="SET NULL"), nullable=True
    )
    original_record_id: Mapped[str] = mapped_column(String(160), nullable=False)
    verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    provenance_metadata: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class LocalityAccessibility(Base):
    """Normalized locality-to-asset distance measurements with typed foreign keys."""

    __tablename__ = "locality_accessibility"
    __table_args__ = (
        CheckConstraint(
            "target_entity_type IN ('aqi_station', 'education_facility', 'healthcare_facility', 'green_space', 'transit_infrastructure')",
            name="ck_loc_access_target_type",
        ),
        CheckConstraint("distance_km >= 0", name="ck_loc_access_distance_nonneg"),
        CheckConstraint(
            """
            (CASE WHEN aqi_station_id IS NOT NULL THEN 1 ELSE 0 END) +
            (CASE WHEN education_facility_id IS NOT NULL THEN 1 ELSE 0 END) +
            (CASE WHEN healthcare_facility_id IS NOT NULL THEN 1 ELSE 0 END) +
            (CASE WHEN green_space_id IS NOT NULL THEN 1 ELSE 0 END) +
            (CASE WHEN transit_infrastructure_id IS NOT NULL THEN 1 ELSE 0 END) = 1
            """,
            name="ck_loc_access_single_typed_target",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    locality_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("localities.id", ondelete="CASCADE"), nullable=False, index=True
    )
    target_entity_type: Mapped[str] = mapped_column(String(48), nullable=False, index=True)
    aqi_station_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("aqi_stations.id", ondelete="CASCADE"), nullable=True, index=True
    )
    education_facility_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("education_facilities.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    healthcare_facility_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("healthcare_facilities.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    green_space_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("green_spaces.id", ondelete="CASCADE"), nullable=True, index=True
    )
    transit_infrastructure_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("transit_infrastructure.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    distance_km: Mapped[float] = mapped_column(Numeric(10, 4), nullable=False)
    distance_unit: Mapped[str] = mapped_column(String(16), nullable=False, server_default="km")
    distance_method: Mapped[str] = mapped_column(
        String(64), nullable=False, server_default="wgs84_geodesic"
    )
    calculated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    processing_version: Mapped[str | None] = mapped_column(String(48), nullable=True)
    source_dataset_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("source_datasets.id", ondelete="SET NULL"), nullable=True
    )
    validation_status: Mapped[str] = mapped_column(
        String(32), nullable=False, server_default="verified"
    )


class CrimeObservation(Base):
    """District and metropolitan-city macro crime statistics (never locality-scored)."""

    __tablename__ = "crime_observations"
    __table_args__ = (
        UniqueConstraint(
            "administrative_unit",
            "geographic_resolution",
            "crime_category",
            "reporting_year",
            "reporting_authority",
            "source_dataset_id",
            name="uq_crime_unit_res_cat_yr_auth_ds",
        ),
        CheckConstraint(
            "geographic_resolution IN ('district', 'metro_city', 'state')",
            name="ck_crime_geo_resolution",
        ),
        CheckConstraint("cases_count IS NULL OR cases_count >= 0", name="ck_crime_cases_nonneg"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    administrative_unit: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    geographic_resolution: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    crime_category: Mapped[str] = mapped_column(String(200), nullable=False)
    cases_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    rate_per_100k: Mapped[float | None] = mapped_column(Numeric(10, 4), nullable=True)
    reporting_year: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    reporting_authority: Mapped[str] = mapped_column(String(80), nullable=False)
    source_dataset_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("source_datasets.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    ingestion_run_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("data_ingestion_runs.id", ondelete="SET NULL"), nullable=True
    )
    original_record_id: Mapped[str] = mapped_column(String(200), nullable=False)
    publication_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    collected_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    limitations: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class PropertyPriceObservation(Base):
    """Locality quarterly property price observations (99acres remains publication-gated)."""

    __tablename__ = "property_price_observations"
    __table_args__ = (
        UniqueConstraint(
            "locality_id",
            "observation_quarter",
            "property_category",
            "area_basis",
            "price_type",
            "source_dataset_id",
            name="uq_price_loc_qtr_cat_area_type_ds",
        ),
        CheckConstraint(
            "price_per_sqft IS NULL OR price_per_sqft > 0",
            name="ck_price_sqft_positive",
        ),
        CheckConstraint(
            "price_type IN ('asking_price', 'registered_transaction', 'circle_rate_benchmark')",
            name="ck_price_type",
        ),
        CheckConstraint(
            "publication_eligibility IN ('public', 'gated_pending_licensing', 'internal_only')",
            name="ck_price_pub_elig",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    locality_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("localities.id", ondelete="CASCADE"), nullable=False, index=True
    )
    observation_quarter: Mapped[str] = mapped_column(String(16), nullable=False, index=True)
    observation_period: Mapped[str | None] = mapped_column(String(64), nullable=True)
    is_partial_period: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("false")
    )
    price_per_sqft: Mapped[float | None] = mapped_column(Numeric(12, 2), nullable=True)
    property_category: Mapped[str] = mapped_column(String(64), nullable=False)
    area_basis: Mapped[str] = mapped_column(String(64), nullable=False)
    price_type: Mapped[str] = mapped_column(String(32), nullable=False)
    source_dataset_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("source_datasets.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    ingestion_run_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("data_ingestion_runs.id", ondelete="SET NULL"), nullable=True
    )
    original_record_id: Mapped[str] = mapped_column(String(160), nullable=False)
    collected_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    data_quality_status: Mapped[str] = mapped_column(
        String(32), nullable=False, server_default="conditional"
    )
    publication_eligibility: Mapped[str] = mapped_column(
        String(32), nullable=False, server_default="gated_pending_licensing"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class MarketBenchmark(Base):
    """City-level housing price indices (NHB RESIDEX Ghaziabad, RBI HPI Delhi)."""

    __tablename__ = "market_benchmarks"
    __table_args__ = (
        UniqueConstraint(
            "index_name",
            "geographic_area",
            "index_type",
            "observation_quarter",
            "source_dataset_id",
            name="uq_benchmark_idx_geo_type_qtr_ds",
        ),
        CheckConstraint(
            "geographic_resolution IN ('city', 'national', 'state')",
            name="ck_benchmark_geo_res",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    provider: Mapped[str] = mapped_column(String(80), nullable=False)
    index_name: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    geographic_area: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    geographic_resolution: Mapped[str] = mapped_column(String(32), nullable=False)
    index_type: Mapped[str] = mapped_column(String(64), nullable=False)
    base_year: Mapped[str] = mapped_column(String(32), nullable=False)
    observation_quarter: Mapped[str] = mapped_column(String(16), nullable=False, index=True)
    index_value: Mapped[float | None] = mapped_column(Numeric(12, 4), nullable=True)
    source_dataset_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("source_datasets.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    ingestion_run_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("data_ingestion_runs.id", ondelete="SET NULL"), nullable=True
    )
    original_record_id: Mapped[str] = mapped_column(String(160), nullable=False)
    collected_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    methodology_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

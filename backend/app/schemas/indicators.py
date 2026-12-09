"""Pydantic schemas for indicator endpoints (AQI, Schools, Healthcare, Green, Transit, Crime, Prices)."""

from datetime import date, datetime
from typing import Any
from pydantic import BaseModel, Field

from app.schemas.common import IndicatorMetadata, MissingnessStatus, PaginationMeta, SourceRef


class AqiStationAssociationOut(BaseModel):
    station_code: str
    official_name: str
    location_name: str | None
    latitude: float
    longitude: float
    distance_km: float
    distance_method: str = "wgs84_geodesic"
    coverage_status: str
    dataset_code: str


class AqiObservationOut(BaseModel):
    pollutant_code: str
    value: float | None
    unit: str
    averaging_period: str
    observed_date: date
    observed_at: datetime | None = None
    geographic_resolution: str = "monitoring_station"
    validation_status: str
    missingness_status: MissingnessStatus
    source_dataset_code: str
    original_record_id: str | None = None


class AqiResponse(BaseModel):
    locality_code: str
    locality_name: str
    coordinate_confidence: str
    nearest_station: AqiStationAssociationOut | None = None
    station_associations: list[AqiStationAssociationOut]
    observations: list[AqiObservationOut]
    pagination: PaginationMeta
    metadata: IndicatorMetadata


class FacilityItemOut(BaseModel):
    facility_code: str
    name: str | None
    category: str
    latitude: float
    longitude: float
    distance_km: float
    ownership: str | None = None
    source: SourceRef
    original_record_id: str
    validation_status: str


class SchoolsResponse(BaseModel):
    locality_code: str
    locality_name: str
    coordinate_confidence: str
    radius_km: float
    school_within_1km: int
    school_within_3km: int
    school_within_5km: int
    nearest_school_km: float | None = None
    nearest_school_name: str | None = None
    category_distribution: dict[str, int]
    facilities: list[FacilityItemOut]
    pagination: PaginationMeta
    metadata: IndicatorMetadata


class HealthcareCategorySummaryOut(BaseModel):
    within_1km: int
    within_3km: int
    within_5km: int
    nearest_km: float | None = None
    nearest_name: str | None = None


class HealthcareResponse(BaseModel):
    locality_code: str
    locality_name: str
    coordinate_confidence: str
    radius_km: float
    category_summary: dict[str, HealthcareCategorySummaryOut]
    facilities: list[FacilityItemOut]
    pagination: PaginationMeta
    metadata: IndicatorMetadata


class SatelliteNdviOut(BaseModel):
    observation_period: str
    season_tag: str
    acquisition_date: date
    buffer_km: float
    mean_ndvi: float | None = None
    median_ndvi: float | None = None
    veg_pct_gt_0_20: float | None = None
    dense_veg_pct_gt_0_30: float | None = None
    satellite_product: str
    scene_id: str
    resolution_m: float
    cloud_pct: float | None = None
    processing_baseline: str | None = None
    source_dataset_code: str


class GreenSpaceOut(BaseModel):
    space_code: str
    name: str | None = None
    category: str
    geometry_type: str
    distance_km: float
    geometry: dict[str, Any] | None = None
    attribution: str | None = None
    source_dataset_code: str
    original_record_id: str


class GreenCoverResponse(BaseModel):
    locality_code: str
    locality_name: str
    coordinate_confidence: str
    satellite_vegetation: list[SatelliteNdviOut]
    osm_green_spaces: list[GreenSpaceOut]
    osm_pagination: PaginationMeta
    metadata: IndicatorMetadata


class TransitItemOut(BaseModel):
    infra_code: str
    name: str
    infra_type: str
    operational_status: str
    distance_km: float
    geometry: dict[str, Any] | None = None
    line_name: str | None = None
    network: str | None = None
    source_dataset_code: str
    original_record_id: str


class TransitResponse(BaseModel):
    locality_code: str
    locality_name: str
    coordinate_confidence: str
    nearest_metro_station: TransitItemOut | None = None
    nearest_rrts_station: TransitItemOut | None = None
    nearest_expressway_km: float | None = None
    nearest_elevated_road_km: float | None = None
    operational_assets: list[TransitItemOut]
    proposed_infrastructure_excluded: list[str]
    metadata: IndicatorMetadata


class CrimeObservationOut(BaseModel):
    administrative_unit: str
    geographic_resolution: str
    reporting_year: int
    reporting_authority: str
    crime_category: str
    cases_count: int | None
    rate_per_100k: float | None = None
    unit: str = "cases"
    source_dataset_code: str
    limitations: str | None = None


class CrimeResponse(BaseModel):
    locality_code: str
    locality_name: str
    context_scope: str = "Ghaziabad District & Metro City Macro Context (Not Locality-Level)"
    observations: list[CrimeObservationOut]
    pagination: PaginationMeta
    metadata: IndicatorMetadata


class MarketBenchmarkOut(BaseModel):
    provider: str
    index_name: str
    geographic_area: str
    geographic_resolution: str
    index_type: str
    base_year: str
    observation_quarter: str
    index_value: float | None = None
    unit: str = "index"
    source_dataset_code: str


class PropertyPricesResponse(BaseModel):
    locality_code: str
    locality_name: str
    locality_prices_status: MissingnessStatus
    locality_prices_reason: str
    eligible_locality_observations: list[dict] = Field(default_factory=list)
    market_benchmarks: list[MarketBenchmarkOut] = Field(default_factory=list)
    metadata: IndicatorMetadata


class FutureProjectOut(BaseModel):
    project_code: str
    name: str
    infrastructure_type: str
    status: str
    description: str | None = None
    announcement_date: date | None = None
    approval_date: date | None = None
    construction_start_date: date | None = None
    expected_operational_date: date | None = None
    actual_operational_date: date | None = None
    last_verified_at: datetime | None = None
    distance_km: float | None = None
    distance_method: str
    impact_type: str
    impact_confidence: str
    impact_description: str | None = None
    impact_verified_at: datetime | None = None
    impact_source_dataset_code: str | None = None
    has_verified_geometry: bool = False
    excluded_from_current_score: bool = True
    source_url: str | None = None
    source_dataset_code: str


class FutureProjectLocalityAssociationOut(BaseModel):
    locality_code: str
    locality_name: str
    coordinate_confidence: str
    distance_km: float | None = None
    distance_method: str
    impact_type: str
    impact_confidence: str
    impact_description: str | None = None
    verified_at: datetime | None = None
    source_dataset_code: str


class FutureProjectRegistryItemOut(BaseModel):
    project_code: str
    name: str
    infrastructure_type: str
    status: str
    description: str | None = None
    announcement_date: date | None = None
    approval_date: date | None = None
    construction_start_date: date | None = None
    expected_operational_date: date | None = None
    actual_operational_date: date | None = None
    last_verified_at: datetime | None = None
    source_url: str | None = None
    source_dataset_code: str
    has_verified_geometry: bool = False
    excluded_from_current_score: bool = True
    associated_localities: list[FutureProjectLocalityAssociationOut]


class FutureInfrastructureRegistryResponse(BaseModel):
    count: int
    include_operational: bool = False
    projects: list[FutureProjectRegistryItemOut]
    metadata: IndicatorMetadata


class FutureInfrastructureResponse(BaseModel):
    locality_code: str
    locality_name: str
    coordinate_confidence: str
    projects: list[FutureProjectOut]
    metadata: IndicatorMetadata

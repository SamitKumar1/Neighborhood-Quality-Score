-- Enable spatial support in the neighbourhood_score database.
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS postgis_topology;
CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- Generated from Alembic upgrade head
BEGIN;

CREATE TABLE alembic_version (
    version_num VARCHAR(32) NOT NULL, 
    CONSTRAINT alembic_version_pkc PRIMARY KEY (version_num)
);

-- Running upgrade  -> c027bfa21d6e

CREATE TABLE data_sources (
    id UUID DEFAULT gen_random_uuid() NOT NULL, 
    source_code VARCHAR(64) NOT NULL, 
    name VARCHAR(160) NOT NULL, 
    organization VARCHAR(160) NOT NULL, 
    source_category VARCHAR(64) NOT NULL, 
    official_url TEXT, 
    license_type VARCHAR(80), 
    attribution_text TEXT, 
    licensing_notes TEXT, 
    created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
    PRIMARY KEY (id)
);

CREATE UNIQUE INDEX ix_data_sources_source_code ON data_sources (source_code);

CREATE TABLE localities (
    id UUID DEFAULT gen_random_uuid() NOT NULL, 
    locality_code VARCHAR(64) NOT NULL, 
    name VARCHAR(120) NOT NULL, 
    city VARCHAR(80) DEFAULT 'Ghaziabad' NOT NULL, 
    district VARCHAR(80) DEFAULT 'Ghaziabad' NOT NULL, 
    state VARCHAR(80) DEFAULT 'Uttar Pradesh' NOT NULL, 
    latitude NUMERIC(10, 7) NOT NULL, 
    longitude NUMERIC(10, 7) NOT NULL, 
    reference_point_geom geometry(POINT,4326) NOT NULL, 
    boundary_geom geometry(MULTIPOLYGON,4326), 
    reference_point_type VARCHAR(40) DEFAULT 'proxy_point' NOT NULL, 
    coordinate_confidence VARCHAR(16) NOT NULL, 
    coordinate_source TEXT NOT NULL, 
    coordinate_verified_at DATE, 
    boundary_availability_status VARCHAR(32) DEFAULT 'unavailable' NOT NULL, 
    limitations TEXT, 
    created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
    PRIMARY KEY (id), 
    CONSTRAINT ck_localities_boundary_status CHECK (boundary_availability_status IN ('verified', 'provisional', 'unavailable')), 
    CONSTRAINT ck_localities_coord_confidence CHECK (coordinate_confidence IN ('high', 'medium', 'low', 'unknown')), 
    CONSTRAINT ck_localities_ref_point_type CHECK (reference_point_type IN ('proxy_point', 'authoritative_centroid', 'ward_centroid')), 
    CONSTRAINT ck_localities_lat_range CHECK (latitude >= -90 AND latitude <= 90), 
    CONSTRAINT ck_localities_lon_range CHECK (longitude >= -180 AND longitude <= 180), 
    UNIQUE (name)
);

CREATE INDEX idx_localities_boundary_geom ON localities USING gist (boundary_geom);

CREATE INDEX idx_localities_reference_point_geom ON localities USING gist (reference_point_geom);

CREATE UNIQUE INDEX ix_localities_locality_code ON localities (locality_code);

CREATE TABLE score_snapshots (
    id UUID DEFAULT gen_random_uuid() NOT NULL, 
    locality_id UUID NOT NULL, 
    score_domain VARCHAR(32) NOT NULL, 
    methodology_version VARCHAR(48) NOT NULL, 
    scoring_date DATE NOT NULL, 
    overall_score NUMERIC(6, 2), 
    coverage_pct NUMERIC(5, 2), 
    confidence_tier VARCHAR(16) NOT NULL, 
    notes TEXT, 
    created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
    PRIMARY KEY (id), 
    CONSTRAINT ck_score_snapshots_confidence CHECK (confidence_tier IN ('high', 'medium', 'low', 'unknown')), 
    CONSTRAINT ck_score_snapshots_domain CHECK (score_domain IN ('current_quality', 'future_infrastructure', 'real_estate_outlook')), 
    FOREIGN KEY(locality_id) REFERENCES localities (id) ON DELETE CASCADE, 
    CONSTRAINT uq_score_snapshot_loc_domain_ver_date UNIQUE (locality_id, score_domain, methodology_version, scoring_date)
);

CREATE INDEX ix_score_snapshots_locality_id ON score_snapshots (locality_id);

CREATE INDEX ix_score_snapshots_score_domain ON score_snapshots (score_domain);

CREATE INDEX ix_score_snapshots_scoring_date ON score_snapshots (scoring_date);

CREATE TABLE source_datasets (
    id UUID DEFAULT gen_random_uuid() NOT NULL, 
    source_id UUID NOT NULL, 
    dataset_code VARCHAR(80) NOT NULL, 
    name VARCHAR(200) NOT NULL, 
    version VARCHAR(64), 
    geographic_coverage VARCHAR(120) NOT NULL, 
    geographic_resolution VARCHAR(64) NOT NULL, 
    temporal_coverage VARCHAR(120), 
    collection_method VARCHAR(120), 
    description TEXT, 
    source_url_or_path TEXT, 
    license_status VARCHAR(64) DEFAULT 'not_verified' NOT NULL, 
    attribution_required BOOLEAN DEFAULT true NOT NULL, 
    scoring_eligibility VARCHAR(24) NOT NULL, 
    ml_eligibility VARCHAR(24) NOT NULL, 
    publication_eligibility VARCHAR(32) NOT NULL, 
    eligibility_reason TEXT, 
    eligibility_reviewed_at TIMESTAMP WITH TIME ZONE, 
    eligibility_source VARCHAR(200), 
    created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
    PRIMARY KEY (id), 
    CONSTRAINT ck_source_datasets_ml_elig CHECK (ml_eligibility IN ('yes', 'conditional', 'no')), 
    CONSTRAINT ck_source_datasets_pub_elig CHECK (publication_eligibility IN ('public', 'public_with_attribution', 'gated_pending_licensing', 'internal_only')), 
    CONSTRAINT ck_source_datasets_scoring_elig CHECK (scoring_eligibility IN ('eligible', 'conditional', 'context_only', 'ineligible')), 
    FOREIGN KEY(source_id) REFERENCES data_sources (id) ON DELETE RESTRICT
);

CREATE UNIQUE INDEX ix_source_datasets_dataset_code ON source_datasets (dataset_code);

CREATE INDEX ix_source_datasets_source_id ON source_datasets (source_id);

CREATE TABLE aqi_stations (
    id UUID DEFAULT gen_random_uuid() NOT NULL, 
    station_code VARCHAR(80) NOT NULL, 
    official_name VARCHAR(200) NOT NULL, 
    location_name VARCHAR(160), 
    latitude NUMERIC(10, 7) NOT NULL, 
    longitude NUMERIC(10, 7) NOT NULL, 
    geom geometry(POINT,4326) NOT NULL, 
    monitoring_organization VARCHAR(120), 
    source_dataset_id UUID NOT NULL, 
    station_metadata JSONB, 
    first_observed_date DATE, 
    last_observed_date DATE, 
    created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
    PRIMARY KEY (id), 
    CONSTRAINT ck_aqi_stations_lat_range CHECK (latitude >= -90 AND latitude <= 90), 
    CONSTRAINT ck_aqi_stations_lon_range CHECK (longitude >= -180 AND longitude <= 180), 
    FOREIGN KEY(source_dataset_id) REFERENCES source_datasets (id) ON DELETE RESTRICT
);

CREATE INDEX idx_aqi_stations_geom ON aqi_stations USING gist (geom);

CREATE INDEX ix_aqi_stations_source_dataset_id ON aqi_stations (source_dataset_id);

CREATE UNIQUE INDEX ix_aqi_stations_station_code ON aqi_stations (station_code);

CREATE TABLE data_ingestion_runs (
    id UUID DEFAULT gen_random_uuid() NOT NULL, 
    dataset_id UUID NOT NULL, 
    started_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
    completed_at TIMESTAMP WITH TIME ZONE, 
    status VARCHAR(24) NOT NULL, 
    records_read INTEGER DEFAULT '0' NOT NULL, 
    records_inserted INTEGER DEFAULT '0' NOT NULL, 
    records_updated INTEGER DEFAULT '0' NOT NULL, 
    records_rejected INTEGER DEFAULT '0' NOT NULL, 
    error_summary TEXT, 
    pipeline_version VARCHAR(64), 
    file_checksum VARCHAR(128), 
    execution_metadata JSONB, 
    PRIMARY KEY (id), 
    CONSTRAINT ck_ingestion_runs_status CHECK (status IN ('running', 'succeeded', 'failed', 'partial')), 
    CONSTRAINT ck_ingestion_runs_inserted_nonneg CHECK (records_inserted >= 0), 
    CONSTRAINT ck_ingestion_runs_read_nonneg CHECK (records_read >= 0), 
    CONSTRAINT ck_ingestion_runs_rejected_nonneg CHECK (records_rejected >= 0), 
    CONSTRAINT ck_ingestion_runs_updated_nonneg CHECK (records_updated >= 0), 
    FOREIGN KEY(dataset_id) REFERENCES source_datasets (id) ON DELETE RESTRICT
);

CREATE INDEX ix_data_ingestion_runs_dataset_id ON data_ingestion_runs (dataset_id);

CREATE TABLE infrastructure_projects (
    id UUID DEFAULT gen_random_uuid() NOT NULL, 
    project_code VARCHAR(48) NOT NULL, 
    name VARCHAR(255) NOT NULL, 
    infrastructure_type VARCHAR(64) NOT NULL, 
    status VARCHAR(32) NOT NULL, 
    announcement_date DATE, 
    approval_date DATE, 
    construction_start_date DATE, 
    expected_operational_date DATE, 
    actual_operational_date DATE, 
    description TEXT, 
    source_dataset_id UUID NOT NULL, 
    source_url TEXT, 
    last_verified_at TIMESTAMP WITH TIME ZONE, 
    created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
    PRIMARY KEY (id), 
    CONSTRAINT ck_infra_projects_status CHECK (status IN ('proposed', 'announced', 'approved', 'land_acquisition', 'under_construction', 'testing', 'operational', 'on_hold', 'cancelled')), 
    FOREIGN KEY(source_dataset_id) REFERENCES source_datasets (id) ON DELETE RESTRICT
);

CREATE INDEX ix_infrastructure_projects_infrastructure_type ON infrastructure_projects (infrastructure_type);

CREATE UNIQUE INDEX ix_infrastructure_projects_project_code ON infrastructure_projects (project_code);

CREATE INDEX ix_infrastructure_projects_source_dataset_id ON infrastructure_projects (source_dataset_id);

CREATE INDEX ix_infrastructure_projects_status ON infrastructure_projects (status);

CREATE TABLE score_components (
    id UUID DEFAULT gen_random_uuid() NOT NULL, 
    snapshot_id UUID NOT NULL, 
    indicator_code VARCHAR(64) NOT NULL, 
    indicator_name VARCHAR(120) NOT NULL, 
    raw_value NUMERIC(14, 4), 
    normalized_value NUMERIC(6, 4), 
    weight NUMERIC(5, 4), 
    confidence_tier VARCHAR(16) NOT NULL, 
    coverage_pct NUMERIC(5, 2), 
    missingness_status VARCHAR(32) NOT NULL, 
    evidence_metadata JSONB, 
    created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
    PRIMARY KEY (id), 
    CONSTRAINT ck_score_components_confidence CHECK (confidence_tier IN ('high', 'medium', 'low', 'unknown')), 
    CONSTRAINT ck_score_components_missingness CHECK (missingness_status IN ('available', 'partial', 'macro_context_only', 'unavailable', 'deferred')), 
    FOREIGN KEY(snapshot_id) REFERENCES score_snapshots (id) ON DELETE CASCADE, 
    CONSTRAINT uq_score_component_snapshot_ind UNIQUE (snapshot_id, indicator_code)
);

CREATE INDEX ix_score_components_snapshot_id ON score_components (snapshot_id);

CREATE TABLE aqi_observations (
    id UUID DEFAULT gen_random_uuid() NOT NULL, 
    station_id UUID NOT NULL, 
    pollutant_code VARCHAR(24) NOT NULL, 
    value NUMERIC(12, 4), 
    unit VARCHAR(32) NOT NULL, 
    averaging_period VARCHAR(16) DEFAULT '24H' NOT NULL, 
    observed_date DATE NOT NULL, 
    observed_at TIMESTAMP WITH TIME ZONE, 
    source_dataset_id UUID NOT NULL, 
    ingestion_run_id UUID, 
    original_record_id VARCHAR(160), 
    collected_at TIMESTAMP WITH TIME ZONE, 
    validation_status VARCHAR(32) DEFAULT 'verified' NOT NULL, 
    processing_metadata JSONB, 
    created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
    PRIMARY KEY (id), 
    CONSTRAINT ck_aqi_obs_pollutant CHECK (pollutant_code IN ('PM2.5', 'PM10', 'NO2', 'SO2', 'NH3', 'CO', 'O3', 'PB')), 
    CONSTRAINT ck_aqi_obs_value_nonneg CHECK (value IS NULL OR value >= 0), 
    FOREIGN KEY(ingestion_run_id) REFERENCES data_ingestion_runs (id) ON DELETE SET NULL, 
    FOREIGN KEY(source_dataset_id) REFERENCES source_datasets (id) ON DELETE RESTRICT, 
    FOREIGN KEY(station_id) REFERENCES aqi_stations (id) ON DELETE CASCADE, 
    CONSTRAINT uq_aqi_obs_station_pollutant_date_dataset UNIQUE (station_id, pollutant_code, observed_date, averaging_period, source_dataset_id)
);

CREATE INDEX ix_aqi_observations_observed_date ON aqi_observations (observed_date);

CREATE INDEX ix_aqi_observations_pollutant_code ON aqi_observations (pollutant_code);

CREATE INDEX ix_aqi_observations_source_dataset_id ON aqi_observations (source_dataset_id);

CREATE INDEX ix_aqi_observations_station_id ON aqi_observations (station_id);

CREATE TABLE crime_observations (
    id UUID DEFAULT gen_random_uuid() NOT NULL, 
    administrative_unit VARCHAR(120) NOT NULL, 
    geographic_resolution VARCHAR(32) NOT NULL, 
    crime_category VARCHAR(200) NOT NULL, 
    cases_count INTEGER, 
    rate_per_100k NUMERIC(10, 4), 
    reporting_year INTEGER NOT NULL, 
    reporting_authority VARCHAR(80) NOT NULL, 
    source_dataset_id UUID NOT NULL, 
    ingestion_run_id UUID, 
    original_record_id VARCHAR(200) NOT NULL, 
    publication_date DATE, 
    collected_at TIMESTAMP WITH TIME ZONE, 
    limitations TEXT, 
    created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
    PRIMARY KEY (id), 
    CONSTRAINT ck_crime_geo_resolution CHECK (geographic_resolution IN ('district', 'metro_city', 'state')), 
    CONSTRAINT ck_crime_cases_nonneg CHECK (cases_count IS NULL OR cases_count >= 0), 
    FOREIGN KEY(ingestion_run_id) REFERENCES data_ingestion_runs (id) ON DELETE SET NULL, 
    FOREIGN KEY(source_dataset_id) REFERENCES source_datasets (id) ON DELETE RESTRICT, 
    CONSTRAINT uq_crime_unit_res_cat_yr_auth_ds UNIQUE (administrative_unit, geographic_resolution, crime_category, reporting_year, reporting_authority, source_dataset_id)
);

CREATE INDEX ix_crime_observations_administrative_unit ON crime_observations (administrative_unit);

CREATE INDEX ix_crime_observations_geographic_resolution ON crime_observations (geographic_resolution);

CREATE INDEX ix_crime_observations_reporting_year ON crime_observations (reporting_year);

CREATE INDEX ix_crime_observations_source_dataset_id ON crime_observations (source_dataset_id);

CREATE TABLE data_quality_checks (
    id UUID DEFAULT gen_random_uuid() NOT NULL, 
    dataset_id UUID, 
    ingestion_run_id UUID, 
    check_name VARCHAR(120) NOT NULL, 
    check_category VARCHAR(64) NOT NULL, 
    status VARCHAR(24) NOT NULL, 
    details TEXT, 
    record_identifier VARCHAR(160), 
    executed_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
    PRIMARY KEY (id), 
    CONSTRAINT ck_data_quality_checks_status CHECK (status IN ('passed', 'warning', 'failed')), 
    FOREIGN KEY(dataset_id) REFERENCES source_datasets (id) ON DELETE CASCADE, 
    FOREIGN KEY(ingestion_run_id) REFERENCES data_ingestion_runs (id) ON DELETE CASCADE
);

CREATE INDEX ix_data_quality_checks_dataset_id ON data_quality_checks (dataset_id);

CREATE INDEX ix_data_quality_checks_ingestion_run_id ON data_quality_checks (ingestion_run_id);

CREATE TABLE education_facilities (
    id UUID DEFAULT gen_random_uuid() NOT NULL, 
    facility_code VARCHAR(120) NOT NULL, 
    name VARCHAR(255), 
    facility_type VARCHAR(64) NOT NULL, 
    classification VARCHAR(64), 
    education_level VARCHAR(64), 
    ownership VARCHAR(64), 
    address TEXT, 
    latitude NUMERIC(10, 7) NOT NULL, 
    longitude NUMERIC(10, 7) NOT NULL, 
    geom geometry(POINT,4326) NOT NULL, 
    source_dataset_id UUID NOT NULL, 
    ingestion_run_id UUID, 
    original_record_id VARCHAR(160) NOT NULL, 
    collected_at TIMESTAMP WITH TIME ZONE, 
    source_updated_at TIMESTAMP WITH TIME ZONE, 
    data_quality_status VARCHAR(32) DEFAULT 'verified' NOT NULL, 
    created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
    PRIMARY KEY (id), 
    CONSTRAINT ck_edu_lat_range CHECK (latitude >= -90 AND latitude <= 90), 
    CONSTRAINT ck_edu_lon_range CHECK (longitude >= -180 AND longitude <= 180), 
    FOREIGN KEY(ingestion_run_id) REFERENCES data_ingestion_runs (id) ON DELETE SET NULL, 
    FOREIGN KEY(source_dataset_id) REFERENCES source_datasets (id) ON DELETE RESTRICT, 
    CONSTRAINT uq_edu_source_record UNIQUE (source_dataset_id, original_record_id)
);

CREATE INDEX idx_education_facilities_geom ON education_facilities USING gist (geom);

CREATE UNIQUE INDEX ix_education_facilities_facility_code ON education_facilities (facility_code);

CREATE INDEX ix_education_facilities_facility_type ON education_facilities (facility_type);

CREATE INDEX ix_education_facilities_source_dataset_id ON education_facilities (source_dataset_id);

CREATE TABLE green_cover_observations (
    id UUID DEFAULT gen_random_uuid() NOT NULL, 
    locality_id UUID NOT NULL, 
    observation_period VARCHAR(64) NOT NULL, 
    season_tag VARCHAR(64) NOT NULL, 
    acquisition_date DATE NOT NULL, 
    buffer_km NUMERIC(6, 2) NOT NULL, 
    mean_ndvi NUMERIC(6, 4), 
    median_ndvi NUMERIC(6, 4), 
    veg_pct_gt_0_20 NUMERIC(6, 2), 
    dense_veg_pct_gt_0_30 NUMERIC(6, 2), 
    satellite_product VARCHAR(80) NOT NULL, 
    scene_id VARCHAR(160) NOT NULL, 
    resolution_m NUMERIC(6, 2) NOT NULL, 
    processing_baseline VARCHAR(32), 
    cloud_pct NUMERIC(5, 2), 
    raster_reference TEXT, 
    analysis_buffer_geom geometry(POLYGON,4326), 
    source_dataset_id UUID NOT NULL, 
    ingestion_run_id UUID, 
    collected_at TIMESTAMP WITH TIME ZONE, 
    created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
    PRIMARY KEY (id), 
    CONSTRAINT ck_green_obs_buffer_pos CHECK (buffer_km > 0), 
    CONSTRAINT ck_green_obs_cloud_range CHECK (cloud_pct IS NULL OR (cloud_pct >= 0 AND cloud_pct <= 100)), 
    FOREIGN KEY(ingestion_run_id) REFERENCES data_ingestion_runs (id) ON DELETE SET NULL, 
    FOREIGN KEY(locality_id) REFERENCES localities (id) ON DELETE CASCADE, 
    FOREIGN KEY(source_dataset_id) REFERENCES source_datasets (id) ON DELETE RESTRICT, 
    CONSTRAINT uq_green_obs_loc_season_scene_ds UNIQUE (locality_id, season_tag, scene_id, source_dataset_id)
);

CREATE INDEX idx_green_cover_observations_analysis_buffer_geom ON green_cover_observations USING gist (analysis_buffer_geom);

CREATE INDEX ix_green_cover_observations_acquisition_date ON green_cover_observations (acquisition_date);

CREATE INDEX ix_green_cover_observations_locality_id ON green_cover_observations (locality_id);

CREATE INDEX ix_green_cover_observations_source_dataset_id ON green_cover_observations (source_dataset_id);

CREATE TABLE green_spaces (
    id UUID DEFAULT gen_random_uuid() NOT NULL, 
    space_code VARCHAR(120) NOT NULL, 
    name VARCHAR(255), 
    green_space_category VARCHAR(64) NOT NULL, 
    geom geometry(GEOMETRY,4326) NOT NULL, 
    area_sqm NUMERIC(14, 2), 
    source_dataset_id UUID NOT NULL, 
    ingestion_run_id UUID, 
    original_record_id VARCHAR(160) NOT NULL, 
    collected_at TIMESTAMP WITH TIME ZONE, 
    attribution_text TEXT, 
    created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
    PRIMARY KEY (id), 
    CONSTRAINT ck_green_space_area_nonneg CHECK (area_sqm IS NULL OR area_sqm >= 0), 
    FOREIGN KEY(ingestion_run_id) REFERENCES data_ingestion_runs (id) ON DELETE SET NULL, 
    FOREIGN KEY(source_dataset_id) REFERENCES source_datasets (id) ON DELETE RESTRICT, 
    CONSTRAINT uq_green_space_src_rec UNIQUE (source_dataset_id, original_record_id)
);

CREATE INDEX idx_green_spaces_geom ON green_spaces USING gist (geom);

CREATE INDEX ix_green_spaces_green_space_category ON green_spaces (green_space_category);

CREATE INDEX ix_green_spaces_source_dataset_id ON green_spaces (source_dataset_id);

CREATE UNIQUE INDEX ix_green_spaces_space_code ON green_spaces (space_code);

CREATE TABLE healthcare_facilities (
    id UUID DEFAULT gen_random_uuid() NOT NULL, 
    facility_code VARCHAR(120) NOT NULL, 
    name VARCHAR(255), 
    facility_category VARCHAR(64) NOT NULL, 
    facility_subtype VARCHAR(64), 
    ownership VARCHAR(64), 
    speciality VARCHAR(120), 
    capacity INTEGER, 
    address TEXT, 
    latitude NUMERIC(10, 7) NOT NULL, 
    longitude NUMERIC(10, 7) NOT NULL, 
    geom geometry(POINT,4326) NOT NULL, 
    source_dataset_id UUID NOT NULL, 
    ingestion_run_id UUID, 
    original_record_id VARCHAR(160) NOT NULL, 
    collected_at TIMESTAMP WITH TIME ZONE, 
    source_updated_at TIMESTAMP WITH TIME ZONE, 
    data_quality_status VARCHAR(32) DEFAULT 'verified' NOT NULL, 
    created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
    PRIMARY KEY (id), 
    CONSTRAINT ck_hc_category CHECK (facility_category IN ('hospital', 'clinic', 'pharmacy', 'doctors', 'centre', 'dentist', 'diagnostic_laboratory', 'other')), 
    CONSTRAINT ck_hc_capacity_nonneg CHECK (capacity IS NULL OR capacity >= 0), 
    CONSTRAINT ck_hc_lat_range CHECK (latitude >= -90 AND latitude <= 90), 
    CONSTRAINT ck_hc_lon_range CHECK (longitude >= -180 AND longitude <= 180), 
    FOREIGN KEY(ingestion_run_id) REFERENCES data_ingestion_runs (id) ON DELETE SET NULL, 
    FOREIGN KEY(source_dataset_id) REFERENCES source_datasets (id) ON DELETE RESTRICT, 
    CONSTRAINT uq_hc_source_record UNIQUE (source_dataset_id, original_record_id)
);

CREATE INDEX idx_healthcare_facilities_geom ON healthcare_facilities USING gist (geom);

CREATE INDEX ix_healthcare_facilities_facility_category ON healthcare_facilities (facility_category);

CREATE UNIQUE INDEX ix_healthcare_facilities_facility_code ON healthcare_facilities (facility_code);

CREATE INDEX ix_healthcare_facilities_source_dataset_id ON healthcare_facilities (source_dataset_id);

CREATE TABLE market_benchmarks (
    id UUID DEFAULT gen_random_uuid() NOT NULL, 
    provider VARCHAR(80) NOT NULL, 
    index_name VARCHAR(120) NOT NULL, 
    geographic_area VARCHAR(80) NOT NULL, 
    geographic_resolution VARCHAR(32) NOT NULL, 
    index_type VARCHAR(64) NOT NULL, 
    base_year VARCHAR(32) NOT NULL, 
    observation_quarter VARCHAR(16) NOT NULL, 
    index_value NUMERIC(12, 4), 
    source_dataset_id UUID NOT NULL, 
    ingestion_run_id UUID, 
    original_record_id VARCHAR(160) NOT NULL, 
    collected_at TIMESTAMP WITH TIME ZONE, 
    methodology_notes TEXT, 
    created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
    PRIMARY KEY (id), 
    CONSTRAINT ck_benchmark_geo_res CHECK (geographic_resolution IN ('city', 'national', 'state')), 
    FOREIGN KEY(ingestion_run_id) REFERENCES data_ingestion_runs (id) ON DELETE SET NULL, 
    FOREIGN KEY(source_dataset_id) REFERENCES source_datasets (id) ON DELETE RESTRICT, 
    CONSTRAINT uq_benchmark_idx_geo_type_qtr_ds UNIQUE (index_name, geographic_area, index_type, observation_quarter, source_dataset_id)
);

CREATE INDEX ix_market_benchmarks_geographic_area ON market_benchmarks (geographic_area);

CREATE INDEX ix_market_benchmarks_index_name ON market_benchmarks (index_name);

CREATE INDEX ix_market_benchmarks_observation_quarter ON market_benchmarks (observation_quarter);

CREATE INDEX ix_market_benchmarks_source_dataset_id ON market_benchmarks (source_dataset_id);

CREATE TABLE project_locality_impact (
    id UUID DEFAULT gen_random_uuid() NOT NULL, 
    project_id UUID NOT NULL, 
    locality_id UUID NOT NULL, 
    distance_km NUMERIC(10, 4), 
    distance_method VARCHAR(64) NOT NULL, 
    impact_description TEXT, 
    impact_type VARCHAR(48) NOT NULL, 
    impact_confidence VARCHAR(16) NOT NULL, 
    source_dataset_id UUID NOT NULL, 
    verified_at TIMESTAMP WITH TIME ZONE, 
    created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
    PRIMARY KEY (id), 
    CONSTRAINT ck_pli_distance_method CHECK (distance_method IN ('straight_line_reference_point', 'locality_boundary', 'route_network', 'other')), 
    CONSTRAINT ck_pli_impact_confidence CHECK (impact_confidence IN ('high', 'medium', 'low', 'unknown')), 
    CONSTRAINT ck_pli_impact_type CHECK (impact_type IN ('connectivity', 'accessibility', 'congestion', 'other')), 
    CONSTRAINT ck_pli_distance_nonneg CHECK (distance_km IS NULL OR distance_km >= 0), 
    FOREIGN KEY(locality_id) REFERENCES localities (id) ON DELETE CASCADE, 
    FOREIGN KEY(project_id) REFERENCES infrastructure_projects (id) ON DELETE CASCADE, 
    FOREIGN KEY(source_dataset_id) REFERENCES source_datasets (id) ON DELETE RESTRICT, 
    CONSTRAINT uq_project_locality_impact_pair UNIQUE (project_id, locality_id)
);

CREATE INDEX ix_project_locality_impact_locality_id ON project_locality_impact (locality_id);

CREATE INDEX ix_project_locality_impact_project_id ON project_locality_impact (project_id);

CREATE INDEX ix_project_locality_impact_source_dataset_id ON project_locality_impact (source_dataset_id);

CREATE TABLE property_price_observations (
    id UUID DEFAULT gen_random_uuid() NOT NULL, 
    locality_id UUID NOT NULL, 
    observation_quarter VARCHAR(16) NOT NULL, 
    observation_period VARCHAR(64), 
    is_partial_period BOOLEAN DEFAULT false NOT NULL, 
    price_per_sqft NUMERIC(12, 2), 
    property_category VARCHAR(64) NOT NULL, 
    area_basis VARCHAR(64) NOT NULL, 
    price_type VARCHAR(32) NOT NULL, 
    source_dataset_id UUID NOT NULL, 
    ingestion_run_id UUID, 
    original_record_id VARCHAR(160) NOT NULL, 
    collected_at TIMESTAMP WITH TIME ZONE, 
    data_quality_status VARCHAR(32) DEFAULT 'conditional' NOT NULL, 
    publication_eligibility VARCHAR(32) DEFAULT 'gated_pending_licensing' NOT NULL, 
    created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
    PRIMARY KEY (id), 
    CONSTRAINT ck_price_type CHECK (price_type IN ('asking_price', 'registered_transaction', 'circle_rate_benchmark')), 
    CONSTRAINT ck_price_pub_elig CHECK (publication_eligibility IN ('public', 'gated_pending_licensing', 'internal_only')), 
    CONSTRAINT ck_price_sqft_positive CHECK (price_per_sqft IS NULL OR price_per_sqft > 0), 
    FOREIGN KEY(ingestion_run_id) REFERENCES data_ingestion_runs (id) ON DELETE SET NULL, 
    FOREIGN KEY(locality_id) REFERENCES localities (id) ON DELETE CASCADE, 
    FOREIGN KEY(source_dataset_id) REFERENCES source_datasets (id) ON DELETE RESTRICT, 
    CONSTRAINT uq_price_loc_qtr_cat_area_type_ds UNIQUE (locality_id, observation_quarter, property_category, area_basis, price_type, source_dataset_id)
);

CREATE INDEX ix_property_price_observations_locality_id ON property_price_observations (locality_id);

CREATE INDEX ix_property_price_observations_observation_quarter ON property_price_observations (observation_quarter);

CREATE INDEX ix_property_price_observations_source_dataset_id ON property_price_observations (source_dataset_id);

CREATE TABLE transit_infrastructure (
    id UUID DEFAULT gen_random_uuid() NOT NULL, 
    infra_code VARCHAR(120) NOT NULL, 
    name VARCHAR(200) NOT NULL, 
    infra_type VARCHAR(48) NOT NULL, 
    network VARCHAR(80), 
    line_name VARCHAR(120), 
    operational_status VARCHAR(24) DEFAULT 'operational' NOT NULL, 
    geom geometry(GEOMETRY,4326) NOT NULL, 
    source_dataset_id UUID NOT NULL, 
    ingestion_run_id UUID, 
    original_record_id VARCHAR(160) NOT NULL, 
    verified_at TIMESTAMP WITH TIME ZONE, 
    provenance_metadata JSONB, 
    created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
    PRIMARY KEY (id), 
    CONSTRAINT ck_transit_infra_type CHECK (infra_type IN ('metro_station', 'rrts_station', 'metro_corridor', 'rrts_corridor', 'elevated_road', 'expressway', 'arterial_road')), 
    CONSTRAINT ck_transit_operational_only CHECK (operational_status IN ('operational', 'completed')), 
    FOREIGN KEY(ingestion_run_id) REFERENCES data_ingestion_runs (id) ON DELETE SET NULL, 
    FOREIGN KEY(source_dataset_id) REFERENCES source_datasets (id) ON DELETE RESTRICT, 
    CONSTRAINT uq_transit_src_rec UNIQUE (source_dataset_id, original_record_id)
);

CREATE INDEX idx_transit_infrastructure_geom ON transit_infrastructure USING gist (geom);

CREATE UNIQUE INDEX ix_transit_infrastructure_infra_code ON transit_infrastructure (infra_code);

CREATE INDEX ix_transit_infrastructure_infra_type ON transit_infrastructure (infra_type);

CREATE INDEX ix_transit_infrastructure_source_dataset_id ON transit_infrastructure (source_dataset_id);

CREATE TABLE locality_accessibility (
    id UUID DEFAULT gen_random_uuid() NOT NULL, 
    locality_id UUID NOT NULL, 
    target_entity_type VARCHAR(48) NOT NULL, 
    aqi_station_id UUID, 
    education_facility_id UUID, 
    healthcare_facility_id UUID, 
    green_space_id UUID, 
    transit_infrastructure_id UUID, 
    distance_km NUMERIC(10, 4) NOT NULL, 
    distance_unit VARCHAR(16) DEFAULT 'km' NOT NULL, 
    distance_method VARCHAR(64) DEFAULT 'wgs84_geodesic' NOT NULL, 
    calculated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
    processing_version VARCHAR(48), 
    source_dataset_id UUID, 
    validation_status VARCHAR(32) DEFAULT 'verified' NOT NULL, 
    PRIMARY KEY (id), 
    CONSTRAINT ck_loc_access_target_type CHECK (target_entity_type IN ('aqi_station', 'education_facility', 'healthcare_facility', 'green_space', 'transit_infrastructure')), 
    CONSTRAINT ck_loc_access_single_typed_target CHECK (
            (CASE WHEN aqi_station_id IS NOT NULL THEN 1 ELSE 0 END) +
            (CASE WHEN education_facility_id IS NOT NULL THEN 1 ELSE 0 END) +
            (CASE WHEN healthcare_facility_id IS NOT NULL THEN 1 ELSE 0 END) +
            (CASE WHEN green_space_id IS NOT NULL THEN 1 ELSE 0 END) +
            (CASE WHEN transit_infrastructure_id IS NOT NULL THEN 1 ELSE 0 END) = 1
            ), 
    CONSTRAINT ck_loc_access_distance_nonneg CHECK (distance_km >= 0), 
    FOREIGN KEY(aqi_station_id) REFERENCES aqi_stations (id) ON DELETE CASCADE, 
    FOREIGN KEY(education_facility_id) REFERENCES education_facilities (id) ON DELETE CASCADE, 
    FOREIGN KEY(green_space_id) REFERENCES green_spaces (id) ON DELETE CASCADE, 
    FOREIGN KEY(healthcare_facility_id) REFERENCES healthcare_facilities (id) ON DELETE CASCADE, 
    FOREIGN KEY(locality_id) REFERENCES localities (id) ON DELETE CASCADE, 
    FOREIGN KEY(source_dataset_id) REFERENCES source_datasets (id) ON DELETE SET NULL, 
    FOREIGN KEY(transit_infrastructure_id) REFERENCES transit_infrastructure (id) ON DELETE CASCADE
);

CREATE INDEX ix_locality_accessibility_aqi_station_id ON locality_accessibility (aqi_station_id);

CREATE INDEX ix_locality_accessibility_education_facility_id ON locality_accessibility (education_facility_id);

CREATE INDEX ix_locality_accessibility_green_space_id ON locality_accessibility (green_space_id);

CREATE INDEX ix_locality_accessibility_healthcare_facility_id ON locality_accessibility (healthcare_facility_id);

CREATE INDEX ix_locality_accessibility_locality_id ON locality_accessibility (locality_id);

CREATE INDEX ix_locality_accessibility_target_entity_type ON locality_accessibility (target_entity_type);

CREATE INDEX ix_locality_accessibility_transit_infrastructure_id ON locality_accessibility (transit_infrastructure_id);

INSERT INTO alembic_version (version_num) VALUES ('c027bfa21d6e') RETURNING alembic_version.version_num;

-- Running upgrade c027bfa21d6e -> b4ff263e0a3e

INSERT INTO localities (
                    locality_code, name, city, district, state,
                    latitude, longitude, reference_point_geom, boundary_geom,
                    reference_point_type, coordinate_confidence, coordinate_source,
                    coordinate_verified_at, boundary_availability_status, limitations
                ) VALUES (
                    'vasundhara', 'Vasundhara', 'Ghaziabad', 'Ghaziabad', 'Uttar Pradesh',
                    28.6628814, 77.3757245, ST_SetSRID(ST_MakePoint(77.3757245, 28.6628814), 4326), NULL,
                    'proxy_point', 'high', 'OSM Nominatim way 513482517 (type=residential, bbox 28.6488052-28.6721610, 77.3505111-77.3993228)',
                    '2026-12-06', 'unavailable', 'Selected Candidate 2 (residential way with bounding box); Candidate 1 (suburb node 28.6619725, 77.3732972) is consistent (~0.26 km away).'
                )
                ON CONFLICT (locality_code) DO NOTHING;;

INSERT INTO localities (
                    locality_code, name, city, district, state,
                    latitude, longitude, reference_point_geom, boundary_geom,
                    reference_point_type, coordinate_confidence, coordinate_source,
                    coordinate_verified_at, boundary_availability_status, limitations
                ) VALUES (
                    'vaishali', 'Vaishali', 'Ghaziabad', 'Ghaziabad', 'Uttar Pradesh',
                    28.6471629, 77.3346949, ST_SetSRID(ST_MakePoint(77.3346949, 28.6471629), 4326), NULL,
                    'proxy_point', 'medium', 'OSM Nominatim node 10811714127 (type=suburb)',
                    '2026-12-06', 'unavailable', 'Selected Candidate 2 (suburb node). Rejected Candidate 1 (node 10314380322) because it points to Vaishali Metro/railway station; no polygon boundary available.'
                )
                ON CONFLICT (locality_code) DO NOTHING;;

INSERT INTO localities (
                    locality_code, name, city, district, state,
                    latitude, longitude, reference_point_geom, boundary_geom,
                    reference_point_type, coordinate_confidence, coordinate_source,
                    coordinate_verified_at, boundary_availability_status, limitations
                ) VALUES (
                    'indirapuram', 'Indirapuram', 'Ghaziabad', 'Ghaziabad', 'Uttar Pradesh',
                    28.6380466, 77.3644168, ST_SetSRID(ST_MakePoint(77.3644168, 28.6380466), 4326), NULL,
                    'proxy_point', 'medium', 'OSM Nominatim way 113685210 (type=neighbourhood, Windsor Park, Indirapuram)',
                    '2026-12-06', 'unavailable', 'No top-level Indirapuram suburb/locality node exists in OSM Nominatim. Used Candidate 1 (Windsor Park residential neighbourhood inside central Indirapuram). Rejected Candidate 2 (mall), Candidate 3 (DPS school in Vasundhara), and out-of-locality school/police hits.'
                )
                ON CONFLICT (locality_code) DO NOTHING;;

INSERT INTO localities (
                    locality_code, name, city, district, state,
                    latitude, longitude, reference_point_geom, boundary_geom,
                    reference_point_type, coordinate_confidence, coordinate_source,
                    coordinate_verified_at, boundary_availability_status, limitations
                ) VALUES (
                    'pratap-vihar', 'Pratap Vihar', 'Ghaziabad', 'Ghaziabad', 'Uttar Pradesh',
                    28.6444638, 77.4097432, ST_SetSRID(ST_MakePoint(77.4097432, 28.6444638), 4326), NULL,
                    'proxy_point', 'medium', 'OSM Nominatim node 4009531294 (type=locality)',
                    '2026-12-06', 'unavailable', 'Kept Candidate 1 (locality node); point-only representation with no polygon boundary.'
                )
                ON CONFLICT (locality_code) DO NOTHING;;

INSERT INTO localities (
                    locality_code, name, city, district, state,
                    latitude, longitude, reference_point_geom, boundary_geom,
                    reference_point_type, coordinate_confidence, coordinate_source,
                    coordinate_verified_at, boundary_availability_status, limitations
                ) VALUES (
                    'mohan-nagar', 'Mohan Nagar', 'Ghaziabad', 'Ghaziabad', 'Uttar Pradesh',
                    28.6785372, 77.3840026, ST_SetSRID(ST_MakePoint(77.3840026, 28.6785372), 4326), NULL,
                    'proxy_point', 'low', 'OSM Nominatim node 6397652318 (type=station, GT Road, Rajendra Nagar)',
                    '2026-12-06', 'unavailable', 'No separate Mohan Nagar suburb/locality node found in OSM. Retained Candidate 1 only as a provisional intersection/metro-station proxy on GT Road (tagged under Rajendra Nagar).'
                )
                ON CONFLICT (locality_code) DO NOTHING;;

CREATE OR REPLACE VIEW public_property_price_observations AS
            SELECT
                ppo.id,
                ppo.locality_id,
                ppo.observation_quarter,
                ppo.observation_period,
                ppo.is_partial_period,
                ppo.price_per_sqft,
                ppo.property_category,
                ppo.area_basis,
                ppo.price_type,
                ppo.source_dataset_id,
                ppo.original_record_id,
                ppo.collected_at,
                ppo.data_quality_status,
                ppo.publication_eligibility,
                ppo.created_at
            FROM property_price_observations ppo
            JOIN source_datasets sd ON sd.id = ppo.source_dataset_id
            WHERE ppo.publication_eligibility = 'public'
              AND sd.publication_eligibility IN ('public', 'public_with_attribution');;

UPDATE alembic_version SET version_num='b4ff263e0a3e' WHERE alembic_version.version_num = 'c027bfa21d6e';

-- Running upgrade b4ff263e0a3e -> 77a8a052f970

ALTER TABLE healthcare_facilities ALTER COLUMN speciality TYPE TEXT;

UPDATE alembic_version SET version_num='77a8a052f970' WHERE alembic_version.version_num = 'b4ff263e0a3e';

-- Running upgrade 77a8a052f970 -> 3b3568d4bcfd

ALTER TABLE source_datasets ADD COLUMN ml_eligibility_reason TEXT;

ALTER TABLE source_datasets ADD COLUMN ml_eligibility_reviewed_at TIMESTAMP WITH TIME ZONE;

ALTER TABLE source_datasets ADD COLUMN ml_eligibility_source VARCHAR(200);

UPDATE source_datasets
            SET ml_eligibility_reason = eligibility_reason,
                ml_eligibility_reviewed_at = eligibility_reviewed_at,
                ml_eligibility_source = COALESCE(eligibility_source, 'Phase 2 source evaluation')
            WHERE ml_eligibility_reason IS NULL;;

UPDATE alembic_version SET version_num='3b3568d4bcfd' WHERE alembic_version.version_num = '77a8a052f970';

COMMIT;


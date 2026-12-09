export type MissingnessStatus =
  | 'OBSERVED'
  | 'NULL_UNAVAILABLE'
  | 'NOT_PUBLISHED'
  | 'SOURCE_NOT_CLEARED'
  | 'INSUFFICIENT_COVERAGE'
  | 'UNAVAILABLE';

export interface IndicatorMetadata {
  geographic_resolution: string;
  validation_status: string;
  missingness_status: MissingnessStatus;
  limitations: string[];
  disclosures: string[];
}

export interface PaginationMeta {
  total: number;
  limit: number;
  offset: number;
}

export interface LocalitySummary {
  locality_code: string;
  name: string;
  city: string;
  district: string;
  state: string;
  latitude: number;
  longitude: number;
  coordinate_confidence: string;
  reference_point_type: string;
  boundary_availability_status: string;
  limitations?: string | null;
  data_availability: Record<string, string>;
}

export interface LocalityListResponse {
  count: number;
  localities: LocalitySummary[];
  disclosures: string[];
}

export interface LocalityDetailResponse extends LocalitySummary {
  coordinate_source: string;
  coordinate_verified_at?: string | null;
  available_domains: string[];
  unavailable_domains: Record<string, string>;
  accessibility_record_counts: Record<string, number>;
}

export interface AqiObservationOut {
  pollutant_code: string;
  value: number | null;
  unit: string;
  averaging_period: string;
  observed_date: string;
  observed_at?: string | null;
  geographic_resolution: string;
  validation_status: string;
  missingness_status: MissingnessStatus;
  source_dataset_code: string;
  original_record_id?: string | null;
}

export interface AqiStationAssociationOut {
  station_code: string;
  official_name: string;
  location_name?: string | null;
  latitude: number;
  longitude: number;
  distance_km: number;
  distance_method: string;
  coverage_status: string;
  dataset_code: string;
}

export interface AqiResponse {
  locality_code: string;
  locality_name: string;
  coordinate_confidence: string;
  nearest_station?: AqiStationAssociationOut | null;
  station_associations: AqiStationAssociationOut[];
  observations: AqiObservationOut[];
  pagination: PaginationMeta;
  metadata: IndicatorMetadata;
}

export interface SourceRef {
  name: string;
  dataset_code: string;
  attribution?: string | null;
}

export interface FacilityItemOut {
  facility_code: string;
  name?: string | null;
  category: string;
  latitude: number;
  longitude: number;
  distance_km: number;
  ownership?: string | null;
  source: SourceRef;
  original_record_id: string;
  validation_status: string;
}

export interface SchoolsResponse {
  locality_code: string;
  locality_name: string;
  coordinate_confidence: string;
  radius_km: number;
  school_within_1km: number;
  school_within_3km: number;
  school_within_5km: number;
  nearest_school_km?: number | null;
  nearest_school_name?: string | null;
  category_distribution: Record<string, number>;
  facilities: FacilityItemOut[];
  pagination: PaginationMeta;
  metadata: IndicatorMetadata;
}

export interface HealthcareCategorySummaryOut {
  within_1km: number;
  within_3km: number;
  within_5km: number;
  nearest_km?: number | null;
  nearest_name?: string | null;
}

export interface HealthcareResponse {
  locality_code: string;
  locality_name: string;
  coordinate_confidence: string;
  radius_km: number;
  category_summary: Record<string, HealthcareCategorySummaryOut>;
  facilities: FacilityItemOut[];
  pagination: PaginationMeta;
  metadata: IndicatorMetadata;
}

export interface SatelliteNdviOut {
  observation_period: string;
  season_tag: string;
  acquisition_date: string;
  buffer_km: number;
  mean_ndvi?: number | null;
  median_ndvi?: number | null;
  veg_pct_gt_0_20?: number | null;
  dense_veg_pct_gt_0_30?: number | null;
  satellite_product: string;
  scene_id: string;
  resolution_m: number;
  cloud_pct?: number | null;
  processing_baseline?: string | null;
  source_dataset_code: string;
}

export interface GeoJsonGeometry {
  type: string;
  coordinates: unknown;
}

export interface GreenSpaceOut {
  space_code: string;
  name?: string | null;
  category: string;
  geometry_type: string;
  distance_km: number;
  geometry?: GeoJsonGeometry | null;
  attribution?: string | null;
  source_dataset_code: string;
  original_record_id: string;
}

export interface GreenCoverResponse {
  locality_code: string;
  locality_name: string;
  coordinate_confidence: string;
  satellite_vegetation: SatelliteNdviOut[];
  osm_green_spaces: GreenSpaceOut[];
  osm_pagination: PaginationMeta;
  metadata: IndicatorMetadata;
}

export interface TransitItemOut {
  infra_code: string;
  name: string;
  infra_type: string;
  operational_status: string;
  distance_km: number;
  geometry?: GeoJsonGeometry | null;
  line_name?: string | null;
  network?: string | null;
  source_dataset_code: string;
  original_record_id: string;
}

export interface TransitResponse {
  locality_code: string;
  locality_name: string;
  coordinate_confidence: string;
  nearest_metro_station?: TransitItemOut | null;
  nearest_rrts_station?: TransitItemOut | null;
  nearest_expressway_km?: number | null;
  nearest_elevated_road_km?: number | null;
  operational_assets: TransitItemOut[];
  proposed_infrastructure_excluded: string[];
  metadata: IndicatorMetadata;
}

export interface FutureProjectOut {
  project_code: string;
  name: string;
  infrastructure_type: string;
  status: string;
  description?: string | null;
  announcement_date?: string | null;
  approval_date?: string | null;
  construction_start_date?: string | null;
  expected_operational_date?: string | null;
  actual_operational_date?: string | null;
  last_verified_at?: string | null;
  distance_km?: number | null;
  distance_method: string;
  impact_type: string;
  impact_confidence: string;
  impact_description?: string | null;
  impact_verified_at?: string | null;
  impact_source_dataset_code?: string | null;
  has_verified_geometry: boolean;
  excluded_from_current_score: boolean;
  source_url?: string | null;
  source_dataset_code: string;
}

export interface FutureProjectLocalityAssociationOut {
  locality_code: string;
  locality_name: string;
  coordinate_confidence: string;
  distance_km?: number | null;
  distance_method: string;
  impact_type: string;
  impact_confidence: string;
  impact_description?: string | null;
  verified_at?: string | null;
  source_dataset_code: string;
}

export interface FutureProjectRegistryItemOut {
  project_code: string;
  name: string;
  infrastructure_type: string;
  status: string;
  description?: string | null;
  announcement_date?: string | null;
  approval_date?: string | null;
  construction_start_date?: string | null;
  expected_operational_date?: string | null;
  actual_operational_date?: string | null;
  last_verified_at?: string | null;
  source_url?: string | null;
  source_dataset_code: string;
  has_verified_geometry: boolean;
  excluded_from_current_score: boolean;
  associated_localities: FutureProjectLocalityAssociationOut[];
}

export interface FutureInfrastructureRegistryResponse {
  count: number;
  include_operational: boolean;
  projects: FutureProjectRegistryItemOut[];
  metadata: IndicatorMetadata;
}

export interface FutureInfrastructureResponse {
  locality_code: string;
  locality_name: string;
  coordinate_confidence: string;
  projects: FutureProjectOut[];
  metadata: IndicatorMetadata;
}

export interface OverviewAqiContext {
  nearest_station?: AqiStationAssociationOut | null;
  latest_observations_sample: AqiObservationOut[];
  geographic_resolution: string;
}

export interface OverviewEducationAccessibility {
  school_within_1km: number;
  school_within_3km: number;
  school_within_5km: number;
  nearest_school_km?: number | null;
  nearest_school_name?: string | null;
  category_distribution: Record<string, number>;
}

export interface OverviewHealthcareAccessibility {
  category_summary: Record<string, HealthcareCategorySummaryOut>;
}

export interface OverviewGreenCover {
  satellite_vegetation_latest?: SatelliteNdviOut | null;
  osm_green_spaces_within_1_5km_count: number;
}

export interface OverviewOperationalTransit {
  nearest_metro_station?: TransitItemOut | null;
  nearest_rrts_station?: TransitItemOut | null;
  nearest_expressway_km?: number | null;
  nearest_elevated_road_km?: number | null;
  proposed_infrastructure_excluded: string[];
}

export interface CrimeObservationOut {
  administrative_unit: string;
  geographic_resolution: string;
  reporting_year: number;
  reporting_authority: string;
  crime_category: string;
  cases_count?: number | null;
  rate_per_100k?: number | null;
  unit: string;
  source_dataset_code: string;
  limitations?: string | null;
}

export interface CrimeResponse {
  locality_code: string;
  locality_name: string;
  context_scope: string;
  observations: CrimeObservationOut[];
  pagination: PaginationMeta;
  metadata: IndicatorMetadata;
}

export interface OverviewCrimeContext {
  context_scope: string;
  total_records: number;
  sample: CrimeObservationOut[];
}

export interface MarketBenchmarkOut {
  provider: string;
  index_name: string;
  geographic_area: string;
  geographic_resolution: string;
  index_type: string;
  base_year: string;
  observation_quarter: string;
  index_value?: number | null;
  unit: string;
  source_dataset_code: string;
}

export interface PropertyPricesResponse {
  locality_code: string;
  locality_name: string;
  locality_prices_status: MissingnessStatus;
  locality_prices_reason: string;
  eligible_locality_observations: Array<Record<string, unknown>>;
  market_benchmarks: MarketBenchmarkOut[];
  metadata: IndicatorMetadata;
}

export interface OverviewPropertyMarketContext {
  locality_prices_status: MissingnessStatus;
  locality_prices_reason: string;
  market_benchmarks_sample: MarketBenchmarkOut[];
}

export interface OverviewFutureInfrastructureContext {
  proposed_projects_count: number;
  excluded_from_current_score: boolean;
  projects: FutureProjectOut[];
}

export interface LocalityOverviewResponse {
  locality: LocalitySummary;
  aqi_context: OverviewAqiContext;
  education_accessibility: OverviewEducationAccessibility;
  healthcare_accessibility: OverviewHealthcareAccessibility;
  green_cover: OverviewGreenCover;
  operational_transit: OverviewOperationalTransit;
  crime_context: OverviewCrimeContext;
  future_infrastructure_context?: OverviewFutureInfrastructureContext;
  property_market_context: OverviewPropertyMarketContext;
  unavailable_indicators: Record<string, MissingnessStatus>;
  disclosures: string[];
}

export interface LocalityComparisonResponse {
  requested_ids: string[];
  localities: LocalityOverviewResponse[];
  disclosures: string[];
}

export interface SourceDatasetOut {
  dataset_code: string;
  dataset_name: string;
  source_name: string;
  organization: string;
  source_category: string;
  description?: string | null;
  geographic_resolution: string;
  temporal_coverage?: string | null;
  license_status: string;
  attribution_requirement?: string | null;
  scoring_eligibility: string;
  ml_eligibility: string;
  ml_eligibility_reason?: string | null;
  ml_eligibility_source?: string | null;
  publication_eligibility: string;
  known_limitations?: string | null;
}

export interface SourcesResponse {
  count: number;
  datasets: SourceDatasetOut[];
  disclosures: string[];
}

export interface HealthResponse {
  status: string;
  service?: string;
}

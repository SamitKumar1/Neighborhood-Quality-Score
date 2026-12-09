"""Typed Pydantic contracts for every separated stage of the V0.1 scoring pipeline."""

from datetime import date, datetime
from typing import Any, Literal

from pydantic import BaseModel, Field

MissingnessCategory = Literal[
    "NO_OBSERVATIONS",
    "SOURCE_UNAVAILABLE",
    "INSUFFICIENT_COVERAGE",
    "UNCERTAIN_GEOGRAPHIC_REFERENCE",
    "NOT_YET_COLLECTED",
    "NOT_APPLICABLE",
    "RESTRICTED_PUBLICATION",
    "INVALID_OBSERVATION",
]

PublicationState = Literal[
    "SCORE_AVAILABLE",
    "SCORE_AVAILABLE_WITH_LIMITATIONS",
    "SCORE_SUPPRESSED",
    "INSUFFICIENT_EVIDENCE",
]


class AqiDailyStationRow(BaseModel):
    observed_date: date
    pollutant_code: str
    value: float | None
    unit: str
    averaging_period: str


class AqiStationCandidate(BaseModel):
    station_code: str
    official_name: str
    location_name: str | None = None
    distance_km: float
    dataset_code: str
    observations: list[AqiDailyStationRow] = Field(default_factory=list)


class NdviInputRecord(BaseModel):
    season_tag: str
    observation_period: str
    acquisition_date: date
    buffer_km: float
    veg_pct_gt_0_20: float | None
    mean_ndvi: float | None = None
    dense_veg_pct_gt_0_30: float | None = None
    processing_baseline: str | None = None
    cloud_pct: float | None = None
    scene_id: str
    dataset_code: str


class FacilityDistanceItem(BaseModel):
    code: str
    name: str | None = None
    category: str
    distance_km: float
    operational_status: str | None = None
    actual_operational_date: date | None = None
    dataset_code: str


class LocalityInputBundle(BaseModel):
    """Raw retrieved evidence bundle for a single canonical locality."""

    locality_code: str
    locality_name: str
    latitude: float
    longitude: float
    coordinate_confidence: str
    reference_point_type: str
    boundary_availability_status: str
    coordinate_source: str
    score_as_of_date: date
    aqi_stations: list[AqiStationCandidate] = Field(default_factory=list)
    ndvi_observations: list[NdviInputRecord] = Field(default_factory=list)
    education_distances: list[FacilityDistanceItem] = Field(default_factory=list)
    healthcare_distances: list[FacilityDistanceItem] = Field(default_factory=list)
    transit_distances: list[FacilityDistanceItem] = Field(default_factory=list)
    excluded_context_notes: dict[str, str] = Field(default_factory=dict)


class EligibilityCheckResult(BaseModel):
    indicator_id: str
    eligible: bool
    eligibility_class: str
    reason: str | None = None


class TemporalValidationResult(BaseModel):
    indicator_id: str
    passed: bool
    is_stale_warning: bool = False
    missingness_status: MissingnessCategory | None = None
    observation_period: str
    latest_observation_date: date | None = None
    age_days: int | None = None
    details: dict[str, Any] = Field(default_factory=dict)
    limitations: list[str] = Field(default_factory=list)


class GeographicValidationResult(BaseModel):
    indicator_id: str
    passed: bool
    is_limited_coverage: bool = False
    missingness_status: MissingnessCategory | None = None
    geographic_resolution: str
    confidence_tier: str
    proxy_distance_km: float | None = None
    limitations: list[str] = Field(default_factory=list)


class IndicatorCalculationResult(BaseModel):
    indicator_id: str
    name: str
    domain_id: str
    available: bool
    raw_measurement: float | None = None
    unit: str
    observation_period: str
    source_dataset_id: str
    geographic_resolution: str
    normalized_value: float | None = None
    base_weight: float
    effective_weight: float
    weighted_contribution: float | None = None
    validation_status: Literal["valid", "valid_with_limitations", "suppressed", "unavailable"]
    missingness_status: MissingnessCategory | None = None
    confidence_tier: str
    limitations: list[str] = Field(default_factory=list)
    intermediate_details: dict[str, Any] = Field(default_factory=dict)


class DomainScoreResult(BaseModel):
    domain_id: str
    domain_name: str
    available: bool
    is_mandatory: bool
    raw_score: float | None = None
    rounded_score: int | None = None
    base_weight: float
    effective_weight: float
    weighted_contribution: float | None = None
    renormalized: bool = False
    validation_status: Literal["valid", "valid_with_limitations", "suppressed"]
    missingness_status: MissingnessCategory | None = None
    indicators: list[IndicatorCalculationResult] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)


class CoverageEvaluation(BaseModel):
    available_domain_count: int
    total_v1_domains: int
    domain_coverage_pct: float
    available_indicator_count: int
    total_v1_indicators: int
    indicator_coverage_pct: float
    mandatory_domains_passed: bool
    missing_mandatory_domains: list[str] = Field(default_factory=list)
    missing_non_mandatory_domains: list[str] = Field(default_factory=list)
    renormalization_applied: bool = False
    renormalization_note: str | None = None


class SuppressionDecision(BaseModel):
    publication_state: PublicationState
    score_suppressed: bool
    band_only: bool = False
    reasons: list[str] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)


class ScenarioScoreResult(BaseModel):
    scenario_id: str
    scenario_name: str
    overall_score: float | None = None
    rounded_score: int | None = None
    domain_scores: dict[str, float | None] = Field(default_factory=dict)


class ScoringExplanation(BaseModel):
    summary: str
    strongest_domain: str | None = None
    weakest_domain: str | None = None
    aqi_seasonal_profile: dict[str, Any] | None = None
    sensitivity_summary: str
    mandatory_scope_disclosure: str
    key_limitations: list[str] = Field(default_factory=list)
    excluded_domains: dict[str, str] = Field(default_factory=dict)


class LocalityScoreResult(BaseModel):
    locality_code: str
    locality_name: str
    coordinate_confidence: str
    geographic_reference: dict[str, Any]
    methodology_version: str
    weight_label: str
    display_label: str
    score_as_of_date: date
    calculated_at: datetime
    publication_state: PublicationState
    central_score: int | None = None
    central_score_exact: float | None = None
    sensitivity_min: int | None = None
    sensitivity_max: int | None = None
    sensitivity_spread: int | None = None
    sensitivity_range_label: str
    score_tier: str | None = None
    band_only: bool = False
    coverage: CoverageEvaluation
    suppression: SuppressionDecision
    domains: list[DomainScoreResult]
    scenarios: list[ScenarioScoreResult]
    explanation: ScoringExplanation
    excluded_domains_status: dict[str, dict[str, str]]


class ScoreBreakdownResponse(BaseModel):
    locality_code: str
    locality_name: str
    methodology_version: str
    score_as_of_date: date
    calculated_at: datetime
    publication_state: PublicationState
    central_score: int | None = None
    sensitivity_min: int | None = None
    sensitivity_max: int | None = None
    included_domains: list[str]
    excluded_indicators: dict[str, dict[str, str]]
    domain_contributions: list[DomainScoreResult]
    indicator_contributions: list[IndicatorCalculationResult]


class ScoreHistoryEntry(BaseModel):
    snapshot_id: str
    score_domain: str
    methodology_version: str
    scoring_date: date
    overall_score: float | None = None
    sensitivity_min: float | None = None
    sensitivity_max: float | None = None
    score_tier: str | None = None
    publication_state: str | None = None
    coverage_pct: float | None = None
    confidence_tier: str
    calculated_at: datetime | None = None
    notes: str | None = None


class ScoreHistoryResponse(BaseModel):
    locality_code: str
    locality_name: str
    count: int
    snapshots: list[ScoreHistoryEntry]


class LocalityCoverageResponse(BaseModel):
    locality_code: str
    locality_name: str
    coordinate_confidence: str
    methodology_version: str
    score_as_of_date: date
    publication_state: PublicationState
    coverage: CoverageEvaluation
    excluded_indicators: dict[str, dict[str, str]]
    limitations: list[str]


class FutureInfrastructureLocalityEndpointResponse(BaseModel):
    locality_code: str
    locality_name: str
    coordinate_confidence: str
    methodology_version: str
    assessment_type: Literal["categorical", "numeric"]
    numerical_score: float | None = None
    numerical_score_suppressed: bool
    categorical_status: str
    secondary_categories: list[str]
    data_sufficiency_gate: dict[str, Any]
    project_inventory_coverage: dict[str, Any]
    locality_association_count: int
    eligible_distance_backed_count: int
    projects: list[dict[str, Any]]
    disclosures: list[str]
    reason: str


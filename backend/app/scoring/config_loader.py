"""Single-source-of-truth loader and validator for V0.1 scoring configuration."""

import json
from datetime import date
from functools import lru_cache
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field, model_validator


class ScoreBreakpoint(BaseModel):
    aqi: float
    score: float


class IndicatorSpec(BaseModel):
    indicator_id: str
    name: str
    domain_id: str
    eligibility: str
    source_dataset_id: str
    unit: str
    direction: str
    weight: float
    intra_domain_weight: float
    included_pollutants: list[str] = Field(default_factory=list)
    excluded_pollutants: list[str] = Field(default_factory=list)
    averaging_period: str | None = None
    target_entity_type: str | None = None
    facility_filter: dict[str, Any] = Field(default_factory=dict)
    normalization: dict[str, Any]
    temporal_rules: dict[str, Any]
    staleness_limits: dict[str, int]


class DomainIndicatorRef(BaseModel):
    indicator_id: str
    intra_domain_weight: float
    effective_weight: float


class DomainSpec(BaseModel):
    domain_id: str
    name: str
    weight: float
    indicators: list[DomainIndicatorRef]


class ScenarioSpec(BaseModel):
    id: str
    name: str
    weights: dict[str, float]
    decay_scale: float
    aqi_normalization: str
    ndvi_max_pct: float
    station_mode: str
    low_coord_distance_jitter_km: float


class ScoreTierSpec(BaseModel):
    tier: str
    min_score: int
    max_score: int


class ScoringSpec(BaseModel):
    spec_version: str
    methodology_version: str
    status: str
    frozen_date: date
    score_as_of_date: date
    weight_label: str
    weight_basis: str
    prohibited_weight_labels: list[str]
    assessments: dict[str, Any]
    missingness_and_coverage_policy: dict[str, Any]
    indicators: dict[str, IndicatorSpec]
    excluded_and_contextual_indicators: dict[str, dict[str, Any]]
    hierarchy_and_weights: dict[str, list[DomainSpec]]
    sensitivity_scenarios: dict[str, Any]
    score_tiers: list[ScoreTierSpec]
    publication_states: list[str]

    @property
    def domains(self) -> list[DomainSpec]:
        return self.hierarchy_and_weights["domains"]

    @property
    def scenarios(self) -> list[ScenarioSpec]:
        return [ScenarioSpec(**s) for s in self.sensitivity_scenarios["scenarios"]]

    @model_validator(mode="after")
    def _validate_weights_and_links(self) -> "ScoringSpec":
        total_domain_weight = sum(d.weight for d in self.domains)
        if abs(total_domain_weight - 1.0) > 1e-6:
            raise ValueError(f"Domain weights must sum to 1.0, got {total_domain_weight}")

        for dom in self.domains:
            intra_sum = sum(ref.intra_domain_weight for ref in dom.indicators)
            if abs(intra_sum - 1.0) > 1e-6:
                raise ValueError(
                    f"Intra-domain weights for '{dom.domain_id}' must sum to 1.0, got {intra_sum}"
                )
            for ref in dom.indicators:
                if ref.indicator_id not in self.indicators:
                    raise ValueError(f"Unknown indicator '{ref.indicator_id}' in domain '{dom.domain_id}'")
                ind = self.indicators[ref.indicator_id]
                if ind.domain_id != dom.domain_id:
                    raise ValueError(
                        f"Indicator '{ref.indicator_id}' domain mismatch: {ind.domain_id} != {dom.domain_id}"
                    )

        for sc in self.scenarios:
            sc_sum = sum(sc.weights.values())
            if abs(sc_sum - 1.0) > 1e-6:
                raise ValueError(f"Scenario '{sc.id}' weights must sum to 1.0, got {sc_sum}")
        return self


_DEFAULT_CONFIG_PATH = Path(__file__).resolve().parents[3] / "config" / "scoring_spec_v0_1.json"


@lru_cache
def load_scoring_spec(config_path: str | None = None) -> ScoringSpec:
    """Load and validate the frozen V0.1 scoring specification from JSON."""
    path = Path(config_path) if config_path else _DEFAULT_CONFIG_PATH
    if not path.exists():
        raise FileNotFoundError(f"Scoring specification file not found: {path}")
    raw = json.loads(path.read_text(encoding="utf-8"))
    return ScoringSpec(**raw)

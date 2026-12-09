"""Pydantic schemas for localities, overview, and comparison endpoints."""

from datetime import date
from typing import Any
from pydantic import BaseModel, Field

from app.schemas.common import MissingnessStatus


class LocalitySummary(BaseModel):
    locality_code: str
    name: str
    city: str
    district: str
    state: str
    latitude: float
    longitude: float
    coordinate_confidence: str
    reference_point_type: str
    boundary_availability_status: str
    limitations: str | None = None
    data_availability: dict[str, str] = Field(default_factory=dict)


class LocalityListResponse(BaseModel):
    count: int
    localities: list[LocalitySummary]
    disclosures: list[str] = Field(default_factory=list)


class LocalityDetailResponse(LocalitySummary):
    coordinate_source: str
    coordinate_verified_at: date | None = None
    available_domains: list[str] = Field(default_factory=list)
    unavailable_domains: dict[str, str] = Field(default_factory=dict)
    accessibility_record_counts: dict[str, int] = Field(default_factory=dict)


class LocalityOverviewResponse(BaseModel):
    locality: LocalitySummary
    aqi_context: dict[str, Any]
    education_accessibility: dict[str, Any]
    healthcare_accessibility: dict[str, Any]
    green_cover: dict[str, Any]
    operational_transit: dict[str, Any]
    crime_context: dict[str, Any]
    future_infrastructure_context: dict[str, Any] = Field(default_factory=dict)
    property_market_context: dict[str, Any]
    unavailable_indicators: dict[str, MissingnessStatus]
    disclosures: list[str] = Field(default_factory=list)


class LocalityComparisonResponse(BaseModel):
    requested_ids: list[str]
    localities: list[LocalityOverviewResponse]
    disclosures: list[str] = Field(default_factory=list)

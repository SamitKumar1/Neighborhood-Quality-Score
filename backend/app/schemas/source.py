"""Pydantic schema for public-safe source metadata endpoint."""

from pydantic import BaseModel, Field


class SourceDatasetOut(BaseModel):
    dataset_code: str
    dataset_name: str
    source_name: str
    organization: str
    source_category: str
    description: str | None = None
    geographic_resolution: str
    temporal_coverage: str | None = None
    license_status: str
    attribution_requirement: str | None = None
    scoring_eligibility: str
    ml_eligibility: str
    ml_eligibility_reason: str | None = None
    ml_eligibility_source: str | None = None
    publication_eligibility: str
    known_limitations: str | None = None


class SourcesResponse(BaseModel):
    count: int
    datasets: list[SourceDatasetOut]
    disclosures: list[str] = Field(default_factory=list)

"""Common reusable Pydantic response schemas for provenance, pagination, and missingness."""

from enum import Enum
from pydantic import BaseModel, Field


class MissingnessStatus(str, Enum):
    OBSERVED = "OBSERVED"
    NULL_UNAVAILABLE = "NULL_UNAVAILABLE"
    NOT_PUBLISHED = "NOT_PUBLISHED"
    SOURCE_NOT_CLEARED = "SOURCE_NOT_CLEARED"
    INSUFFICIENT_COVERAGE = "INSUFFICIENT_COVERAGE"
    UNAVAILABLE = "UNAVAILABLE"


class SourceRef(BaseModel):
    name: str
    dataset_code: str
    attribution: str | None = None


class PaginationMeta(BaseModel):
    total: int
    limit: int
    offset: int


class IndicatorMetadata(BaseModel):
    geographic_resolution: str
    validation_status: str
    missingness_status: MissingnessStatus
    limitations: list[str] = Field(default_factory=list)
    disclosures: list[str] = Field(default_factory=list)

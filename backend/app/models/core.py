"""Core provenance, canonical locality, and ingestion audit ORM models."""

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
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.connection import Base


class Locality(Base):
    """Canonical locality registry with point proxy and nullable verified boundary."""

    __tablename__ = "localities"
    __table_args__ = (
        CheckConstraint("latitude >= -90 AND latitude <= 90", name="ck_localities_lat_range"),
        CheckConstraint("longitude >= -180 AND longitude <= 180", name="ck_localities_lon_range"),
        CheckConstraint(
            "reference_point_type IN ('proxy_point', 'authoritative_centroid', 'ward_centroid')",
            name="ck_localities_ref_point_type",
        ),
        CheckConstraint(
            "coordinate_confidence IN ('high', 'medium', 'low', 'unknown')",
            name="ck_localities_coord_confidence",
        ),
        CheckConstraint(
            "boundary_availability_status IN ('verified', 'provisional', 'unavailable')",
            name="ck_localities_boundary_status",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    locality_code: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    city: Mapped[str] = mapped_column(String(80), nullable=False, server_default="Ghaziabad")
    district: Mapped[str] = mapped_column(String(80), nullable=False, server_default="Ghaziabad")
    state: Mapped[str] = mapped_column(String(80), nullable=False, server_default="Uttar Pradesh")
    latitude: Mapped[float] = mapped_column(Numeric(10, 7), nullable=False)
    longitude: Mapped[float] = mapped_column(Numeric(10, 7), nullable=False)
    reference_point_geom: Mapped[object] = mapped_column(
        Geometry(geometry_type="POINT", srid=4326, spatial_index=True), nullable=False
    )
    boundary_geom: Mapped[object | None] = mapped_column(
        Geometry(geometry_type="MULTIPOLYGON", srid=4326, spatial_index=True), nullable=True
    )
    reference_point_type: Mapped[str] = mapped_column(
        String(40), nullable=False, server_default="proxy_point"
    )
    coordinate_confidence: Mapped[str] = mapped_column(String(16), nullable=False)
    coordinate_source: Mapped[str] = mapped_column(Text, nullable=False)
    coordinate_verified_at: Mapped[date | None] = mapped_column(Date, nullable=True)
    boundary_availability_status: Mapped[str] = mapped_column(
        String(32), nullable=False, server_default="unavailable"
    )
    limitations: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )


class DataSource(Base):
    """Registry of original data providers and licensing metadata."""

    __tablename__ = "data_sources"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    source_code: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    organization: Mapped[str] = mapped_column(String(160), nullable=False)
    source_category: Mapped[str] = mapped_column(String(64), nullable=False)
    official_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    license_type: Mapped[str | None] = mapped_column(String(80), nullable=True)
    attribution_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    licensing_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    datasets: Mapped[list["SourceDataset"]] = relationship(back_populates="source")


class SourceDataset(Base):
    """Individual datasets and versions with separated scoring, ML, and publication gates."""

    __tablename__ = "source_datasets"
    __table_args__ = (
        CheckConstraint(
            "scoring_eligibility IN ('eligible', 'conditional', 'context_only', 'ineligible')",
            name="ck_source_datasets_scoring_elig",
        ),
        CheckConstraint(
            "ml_eligibility IN ('yes', 'conditional', 'no')",
            name="ck_source_datasets_ml_elig",
        ),
        CheckConstraint(
            "publication_eligibility IN ('public', 'public_with_attribution', 'gated_pending_licensing', 'internal_only')",
            name="ck_source_datasets_pub_elig",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    source_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("data_sources.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    dataset_code: Mapped[str] = mapped_column(String(80), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    version: Mapped[str | None] = mapped_column(String(64), nullable=True)
    geographic_coverage: Mapped[str] = mapped_column(String(120), nullable=False)
    geographic_resolution: Mapped[str] = mapped_column(String(64), nullable=False)
    temporal_coverage: Mapped[str | None] = mapped_column(String(120), nullable=True)
    collection_method: Mapped[str | None] = mapped_column(String(120), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    source_url_or_path: Mapped[str | None] = mapped_column(Text, nullable=True)
    license_status: Mapped[str] = mapped_column(
        String(64), nullable=False, server_default="not_verified"
    )
    attribution_required: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("true")
    )
    scoring_eligibility: Mapped[str] = mapped_column(String(24), nullable=False)
    ml_eligibility: Mapped[str] = mapped_column(String(24), nullable=False)
    ml_eligibility_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    ml_eligibility_reviewed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    ml_eligibility_source: Mapped[str | None] = mapped_column(String(200), nullable=True)
    publication_eligibility: Mapped[str] = mapped_column(String(32), nullable=False)
    eligibility_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    eligibility_reviewed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    eligibility_source: Mapped[str | None] = mapped_column(String(200), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    source: Mapped["DataSource"] = relationship(back_populates="datasets")


class DataIngestionRun(Base):
    """Execution audit record for every dataset ingestion run."""

    __tablename__ = "data_ingestion_runs"
    __table_args__ = (
        CheckConstraint(
            "status IN ('running', 'succeeded', 'failed', 'partial')",
            name="ck_ingestion_runs_status",
        ),
        CheckConstraint("records_read >= 0", name="ck_ingestion_runs_read_nonneg"),
        CheckConstraint("records_inserted >= 0", name="ck_ingestion_runs_inserted_nonneg"),
        CheckConstraint("records_updated >= 0", name="ck_ingestion_runs_updated_nonneg"),
        CheckConstraint("records_rejected >= 0", name="ck_ingestion_runs_rejected_nonneg"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    dataset_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("source_datasets.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str] = mapped_column(String(24), nullable=False)
    records_read: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    records_inserted: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    records_updated: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    records_rejected: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    error_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    pipeline_version: Mapped[str | None] = mapped_column(String(64), nullable=True)
    file_checksum: Mapped[str | None] = mapped_column(String(128), nullable=True)
    execution_metadata: Mapped[dict | None] = mapped_column(JSONB, nullable=True)


class DataQualityCheck(Base):
    """Automated validation checks linked to datasets or ingestion runs."""

    __tablename__ = "data_quality_checks"
    __table_args__ = (
        CheckConstraint(
            "status IN ('passed', 'warning', 'failed')",
            name="ck_data_quality_checks_status",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    dataset_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("source_datasets.id", ondelete="CASCADE"), nullable=True, index=True
    )
    ingestion_run_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("data_ingestion_runs.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    check_name: Mapped[str] = mapped_column(String(120), nullable=False)
    check_category: Mapped[str] = mapped_column(String(64), nullable=False)
    status: Mapped[str] = mapped_column(String(24), nullable=False)
    details: Mapped[str | None] = mapped_column(Text, nullable=True)
    record_identifier: Mapped[str | None] = mapped_column(String(160), nullable=True)
    executed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

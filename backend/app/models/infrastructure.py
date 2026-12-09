"""Infrastructure project lifecycle and many-to-many project-locality impact models."""

import uuid
from datetime import date, datetime

from sqlalchemy import (
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.database.connection import Base


class InfrastructureProject(Base):
    """Lifecycle registry for proposed, under-construction, and operational infra projects."""

    __tablename__ = "infrastructure_projects"
    __table_args__ = (
        CheckConstraint(
            "status IN ('proposed', 'announced', 'approved', 'land_acquisition', 'under_construction', 'testing', 'operational', 'on_hold', 'cancelled')",
            name="ck_infra_projects_status",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    project_code: Mapped[str] = mapped_column(String(48), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    infrastructure_type: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    announcement_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    approval_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    construction_start_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    expected_operational_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    actual_operational_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    source_dataset_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("source_datasets.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    source_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    last_verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )


class ProjectLocalityImpact(Base):
    """Many-to-many evidence-backed relationship between infrastructure projects and localities."""

    __tablename__ = "project_locality_impact"
    __table_args__ = (
        UniqueConstraint("project_id", "locality_id", name="uq_project_locality_impact_pair"),
        CheckConstraint("distance_km IS NULL OR distance_km >= 0", name="ck_pli_distance_nonneg"),
        CheckConstraint(
            "distance_method IN ('straight_line_reference_point', 'locality_boundary', 'route_network', 'other')",
            name="ck_pli_distance_method",
        ),
        CheckConstraint(
            "impact_type IN ('connectivity', 'accessibility', 'congestion', 'other')",
            name="ck_pli_impact_type",
        ),
        CheckConstraint(
            "impact_confidence IN ('high', 'medium', 'low', 'unknown')",
            name="ck_pli_impact_confidence",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    project_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("infrastructure_projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    locality_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("localities.id", ondelete="CASCADE"), nullable=False, index=True
    )
    distance_km: Mapped[float | None] = mapped_column(Numeric(10, 4), nullable=True)
    distance_method: Mapped[str] = mapped_column(String(64), nullable=False)
    impact_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    impact_type: Mapped[str] = mapped_column(String(48), nullable=False)
    impact_confidence: Mapped[str] = mapped_column(String(16), nullable=False)
    source_dataset_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("source_datasets.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

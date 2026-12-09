"""Scoring-support ORM models separating Current Quality, Future Infra, and Real Estate."""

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
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.connection import Base


class ScoreSnapshot(Base):
    """Versioned locality score snapshot for a specific domain (never merged across domains)."""

    __tablename__ = "score_snapshots"
    __table_args__ = (
        UniqueConstraint(
            "locality_id",
            "score_domain",
            "methodology_version",
            "scoring_date",
            name="uq_score_snapshot_loc_domain_ver_date",
        ),
        CheckConstraint(
            "score_domain IN ('current_quality', 'future_infrastructure', 'real_estate_outlook')",
            name="ck_score_snapshots_domain",
        ),
        CheckConstraint(
            "confidence_tier IN ('high', 'medium', 'low', 'unknown')",
            name="ck_score_snapshots_confidence",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    locality_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("localities.id", ondelete="CASCADE"), nullable=False, index=True
    )
    score_domain: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    methodology_version: Mapped[str] = mapped_column(String(48), nullable=False)
    scoring_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    overall_score: Mapped[float | None] = mapped_column(Numeric(6, 2), nullable=True)
    sensitivity_min: Mapped[float | None] = mapped_column(Numeric(6, 2), nullable=True)
    sensitivity_max: Mapped[float | None] = mapped_column(Numeric(6, 2), nullable=True)
    score_tier: Mapped[str | None] = mapped_column(String(32), nullable=True)
    publication_state: Mapped[str | None] = mapped_column(String(48), nullable=True)
    calculated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    coverage_pct: Mapped[float | None] = mapped_column(Numeric(5, 2), nullable=True)
    confidence_tier: Mapped[str] = mapped_column(String(16), nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    input_references: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    domain_contributions: Mapped[list | dict | None] = mapped_column(JSONB, nullable=True)
    sensitivity_scenarios: Mapped[list | dict | None] = mapped_column(JSONB, nullable=True)
    coverage_details: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    limitations: Mapped[list | dict | None] = mapped_column(JSONB, nullable=True)
    methodology_metadata: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    categorical_assessment: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    components: Mapped[list["ScoreComponent"]] = relationship(
        back_populates="snapshot", cascade="all, delete-orphan"
    )


class ScoreComponent(Base):
    """Indicator-level score component with explicit missingness and evidence metadata."""

    __tablename__ = "score_components"
    __table_args__ = (
        UniqueConstraint("snapshot_id", "indicator_code", name="uq_score_component_snapshot_ind"),
        CheckConstraint(
            "confidence_tier IN ('high', 'medium', 'low', 'unknown')",
            name="ck_score_components_confidence",
        ),
        CheckConstraint(
            "missingness_status IN ('available', 'partial', 'macro_context_only', 'unavailable', 'deferred')",
            name="ck_score_components_missingness",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    snapshot_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("score_snapshots.id", ondelete="CASCADE"), nullable=False, index=True
    )
    indicator_code: Mapped[str] = mapped_column(String(64), nullable=False)
    indicator_name: Mapped[str] = mapped_column(String(120), nullable=False)
    raw_value: Mapped[float | None] = mapped_column(Numeric(14, 4), nullable=True)
    normalized_value: Mapped[float | None] = mapped_column(Numeric(6, 4), nullable=True)
    weight: Mapped[float | None] = mapped_column(Numeric(5, 4), nullable=True)
    confidence_tier: Mapped[str] = mapped_column(String(16), nullable=False)
    coverage_pct: Mapped[float | None] = mapped_column(Numeric(5, 2), nullable=True)
    missingness_status: Mapped[str] = mapped_column(String(32), nullable=False)
    evidence_metadata: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    snapshot: Mapped["ScoreSnapshot"] = relationship(back_populates="components")

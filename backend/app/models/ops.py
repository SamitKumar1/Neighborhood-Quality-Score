"""Operational tables for Phase 7: runtime kill switch, data changelog, and issue reporting."""

import uuid
from datetime import date, datetime

from sqlalchemy import Boolean, CheckConstraint, Date, DateTime, String, Text, func, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.database.connection import Base


class PublicationOverride(Base):
    """Runtime kill-switch overrides to suppress a locality score, indicator, or dataset without redeployment."""

    __tablename__ = "publication_overrides"
    __table_args__ = (
        CheckConstraint(
            "target_type IN ('locality_score', 'indicator', 'dataset')",
            name="ck_pub_override_target_type",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    target_type: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    target_code: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    locality_code: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    is_suppressed: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("true")
    )
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    suppressed_by: Mapped[str] = mapped_column(String(80), nullable=False, server_default="ops")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )


class DataChangelogEntry(Base):
    """Public versioned changelog and errata for methodology or published-data updates."""

    __tablename__ = "data_changelog_entries"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    version_id: Mapped[str] = mapped_column(String(48), nullable=False, index=True)
    published_date: Mapped[date] = mapped_column(Date, nullable=False)
    change_description: Mapped[str] = mapped_column(Text, nullable=False)
    affected_scope: Mapped[str] = mapped_column(String(200), nullable=False)
    source_or_methodology_change: Mapped[str] = mapped_column(String(120), nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class DataIssueReport(Base):
    """Trackable public data-issue reports (anonymous by default)."""

    __tablename__ = "data_issue_reports"
    __table_args__ = (
        CheckConstraint(
            "status IN ('open', 'investigating', 'resolved', 'wont_fix')",
            name="ck_issue_report_status",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    issue_code: Mapped[str] = mapped_column(String(32), unique=True, nullable=False, index=True)
    reported_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    affected_target: Mapped[str] = mapped_column(String(120), nullable=False)
    issue_category: Mapped[str] = mapped_column(String(64), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    optional_contact: Mapped[str | None] = mapped_column(String(160), nullable=True)
    status: Mapped[str] = mapped_column(
        String(24), nullable=False, server_default="open"
    )
    resolution_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

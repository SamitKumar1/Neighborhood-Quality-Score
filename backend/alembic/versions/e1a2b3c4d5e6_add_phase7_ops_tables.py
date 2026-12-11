"""add_phase7_ops_tables

Revision ID: e1a2b3c4d5e6
Revises: b1bee717a8fe
Create Date: 2026-12-11
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "e1a2b3c4d5e6"
down_revision = "b1bee717a8fe"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "publication_overrides",
        sa.Column("id", postgresql.UUID(as_uuid=True), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("target_type", sa.String(length=32), nullable=False),
        sa.Column("target_code", sa.String(length=80), nullable=False),
        sa.Column("locality_code", sa.String(length=64), nullable=True),
        sa.Column("is_suppressed", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.Column("reason", sa.Text(), nullable=False),
        sa.Column("suppressed_by", sa.String(length=80), server_default="ops", nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint("target_type IN ('locality_score', 'indicator', 'dataset')", name="ck_pub_override_target_type"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_publication_overrides_target_type", "publication_overrides", ["target_type"])
    op.create_index("ix_publication_overrides_target_code", "publication_overrides", ["target_code"])
    op.create_index("ix_publication_overrides_locality_code", "publication_overrides", ["locality_code"])

    op.create_table(
        "data_changelog_entries",
        sa.Column("id", postgresql.UUID(as_uuid=True), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("version_id", sa.String(length=48), nullable=False),
        sa.Column("published_date", sa.Date(), nullable=False),
        sa.Column("change_description", sa.Text(), nullable=False),
        sa.Column("affected_scope", sa.String(length=200), nullable=False),
        sa.Column("source_or_methodology_change", sa.String(length=120), nullable=False),
        sa.Column("reason", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_data_changelog_entries_version_id", "data_changelog_entries", ["version_id"])

    op.create_table(
        "data_issue_reports",
        sa.Column("id", postgresql.UUID(as_uuid=True), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("issue_code", sa.String(length=32), nullable=False),
        sa.Column("reported_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("affected_target", sa.String(length=120), nullable=False),
        sa.Column("issue_category", sa.String(length=64), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("optional_contact", sa.String(length=160), nullable=True),
        sa.Column("status", sa.String(length=24), server_default="open", nullable=False),
        sa.Column("resolution_note", sa.Text(), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint("status IN ('open', 'investigating', 'resolved', 'wont_fix')", name="ck_issue_report_status"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("issue_code"),
    )
    op.create_index("ix_data_issue_reports_issue_code", "data_issue_reports", ["issue_code"])

    op.execute(
        """
        INSERT INTO data_changelog_entries
            (version_id, published_date, change_description, affected_scope, source_or_methodology_change, reason)
        VALUES
            (
                'v0.1-frozen',
                '2026-12-10',
                'Initial V1 Pilot release across 5 Ghaziabad localities (Vasundhara, Vaishali, Indirapuram, Pratap Vihar, Mohan Nagar). Water & Power excluded as unavailable; Future Infrastructure numerical score suppressed; 99acres gated under Track B.',
                'All 5 pilot localities; Current Quality (5 domains) & Future Infrastructure',
                'Methodology v0.1-frozen + Track A publication boundary',
                'Baseline controlled usability pilot release'
            )
        """
    )


def downgrade() -> None:
    op.drop_index("ix_data_issue_reports_issue_code", table_name="data_issue_reports")
    op.drop_table("data_issue_reports")
    op.drop_index("ix_data_changelog_entries_version_id", table_name="data_changelog_entries")
    op.drop_table("data_changelog_entries")
    op.drop_index("ix_publication_overrides_locality_code", table_name="publication_overrides")
    op.drop_index("ix_publication_overrides_target_code", table_name="publication_overrides")
    op.drop_index("ix_publication_overrides_target_type", table_name="publication_overrides")
    op.drop_table("publication_overrides")

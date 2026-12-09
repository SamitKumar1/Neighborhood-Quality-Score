"""Seed 5 canonical pilot localities from validated_localities.json and enforce public price view.

Revision ID: b4ff263e0a3e
Revises: c027bfa21d6e
Create Date: 2026-12-08 01:45:00.000000
"""

import json
from pathlib import Path
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "b4ff263e0a3e"
down_revision: Union[str, Sequence[str], None] = "c027bfa21d6e"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_VALIDATED_LOCALITIES = (
    Path(__file__).resolve().parents[2]
    / "research"
    / "aqi"
    / "processed"
    / "validated_localities.json"
)


def _sql_str(val: str | None) -> str:
    if val is None:
        return "NULL"
    return "'" + val.replace("'", "''") + "'"


def upgrade() -> None:
    """Seed canonical localities and create publication-gated public price view."""
    localities = json.loads(_VALIDATED_LOCALITIES.read_text(encoding="utf-8"))
    for loc in localities:
        code = loc["locality"].lower().replace(" ", "-")
        name = loc["locality"]
        lat = float(loc["latitude"])
        lon = float(loc["longitude"])
        conf = loc["coordinate_confidence"].lower()
        src = loc["coordinate_source"]
        note = loc.get("validation_note")
        ref_type = "proxy_point"
        op.execute(
            sa.text(
                f"""
                INSERT INTO localities (
                    locality_code, name, city, district, state,
                    latitude, longitude, reference_point_geom, boundary_geom,
                    reference_point_type, coordinate_confidence, coordinate_source,
                    coordinate_verified_at, boundary_availability_status, limitations
                ) VALUES (
                    {_sql_str(code)}, {_sql_str(name)}, 'Ghaziabad', 'Ghaziabad', 'Uttar Pradesh',
                    {lat}, {lon}, ST_SetSRID(ST_MakePoint({lon}, {lat}), 4326), NULL,
                    {_sql_str(ref_type)}, {_sql_str(conf)}, {_sql_str(src)},
                    '2026-12-06', 'unavailable', {_sql_str(note)}
                )
                ON CONFLICT (locality_code) DO NOTHING;
                """
            )
        )

    op.execute(
        sa.text(
            """
            CREATE OR REPLACE VIEW public_property_price_observations AS
            SELECT
                ppo.id,
                ppo.locality_id,
                ppo.observation_quarter,
                ppo.observation_period,
                ppo.is_partial_period,
                ppo.price_per_sqft,
                ppo.property_category,
                ppo.area_basis,
                ppo.price_type,
                ppo.source_dataset_id,
                ppo.original_record_id,
                ppo.collected_at,
                ppo.data_quality_status,
                ppo.publication_eligibility,
                ppo.created_at
            FROM property_price_observations ppo
            JOIN source_datasets sd ON sd.id = ppo.source_dataset_id
            WHERE ppo.publication_eligibility = 'public'
              AND sd.publication_eligibility IN ('public', 'public_with_attribution');
            """
        )
    )


def downgrade() -> None:
    """Drop public price view and remove seeded canonical localities."""
    op.execute(sa.text("DROP VIEW IF EXISTS public_property_price_observations;"))
    op.execute(
        sa.text(
            """
            DELETE FROM localities
            WHERE locality_code IN ('vasundhara', 'vaishali', 'indirapuram', 'pratap-vihar', 'mohan-nagar');
            """
        )
    )

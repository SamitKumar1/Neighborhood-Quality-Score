"""Core PostGIS spatial queries and idempotent locality_accessibility persistence."""

from datetime import datetime, timezone
from typing import Any

from sqlalchemy import delete, select, text
from sqlalchemy.orm import Session

from app.models.core import Locality
from app.models.indicators import LocalityAccessibility

PROCESSING_VERSION = "3.5.0"


def fetch_canonical_localities(session: Session) -> list[Locality]:
    """Return all canonical localities ordered by name."""
    return list(session.execute(select(Locality).order_by(Locality.name)).scalars().all())


def validate_spatial_integrity(session: Session) -> dict[str, Any]:
    """Verify PostGIS geometry validity, SRID 4326, and Mohan Nagar / boundary rules."""
    checks: dict[str, Any] = {}
    tables = [
        ("localities", "reference_point_geom"),
        ("aqi_stations", "geom"),
        ("education_facilities", "geom"),
        ("healthcare_facilities", "geom"),
        ("green_spaces", "geom"),
        ("transit_infrastructure", "geom"),
    ]
    for tbl, col in tables:
        row = session.execute(
            text(
                f"""
                SELECT
                    COUNT(*) AS total,
                    COUNT(*) FILTER (WHERE NOT ST_IsValid({col})) AS invalid_geom,
                    COUNT(*) FILTER (WHERE ST_SRID({col}) != 4326) AS wrong_srid
                FROM {tbl}
                """
            )
        ).mappings().one()
        checks[tbl] = dict(row)

    mohan = session.execute(
        select(Locality).where(Locality.locality_code == "mohan-nagar")
    ).scalar_one_or_none()
    checks["mohan_nagar_low_confidence"] = (
        mohan is not None
        and mohan.coordinate_confidence == "low"
        and mohan.boundary_geom is None
    )
    return checks


def compute_geodesic_distances(
    session: Session,
    target_table: str,
    geom_col: str = "geom",
    extra_select: str = "",
    where_clause: str = "TRUE",
) -> list[dict[str, Any]]:
    """Compute WGS84 geodesic distances (km) from each locality reference point to target assets."""
    extra = f", {extra_select}" if extra_select else ""
    sql = text(
        f"""
        SELECT
            l.id AS locality_id,
            l.locality_code,
            l.name AS locality_name,
            l.coordinate_confidence,
            t.id AS target_id,
            t.source_dataset_id AS source_dataset_id,
            ROUND((ST_Distance(l.reference_point_geom::geography, t.{geom_col}::geography) / 1000.0)::numeric, 4) AS distance_km
            {extra}
        FROM localities l
        CROSS JOIN {target_table} t
        WHERE {where_clause}
        ORDER BY l.name, distance_km ASC
        """
    )
    return [dict(r) for r in session.execute(sql).mappings().all()]


def replace_locality_accessibility(
    session: Session,
    target_entity_type: str,
    fk_column: str,
    rows: list[dict[str, Any]],
) -> int:
    """Atomically replace derived accessibility rows for a target_entity_type (idempotent)."""
    session.execute(
        delete(LocalityAccessibility).where(
            LocalityAccessibility.target_entity_type == target_entity_type
        )
    )
    now = datetime.now(timezone.utc)
    objects = []
    for r in rows:
        kwargs: dict[str, Any] = {
            "locality_id": r["locality_id"],
            "target_entity_type": target_entity_type,
            fk_column: r["target_id"],
            "distance_km": float(r["distance_km"]),
            "distance_unit": "km",
            "distance_method": "wgs84_geodesic",
            "calculated_at": now,
            "processing_version": PROCESSING_VERSION,
            "source_dataset_id": r.get("source_dataset_id"),
            "validation_status": "verified",
        }
        objects.append(LocalityAccessibility(**kwargs))
    if objects:
        session.add_all(objects)
    session.flush()
    return len(objects)

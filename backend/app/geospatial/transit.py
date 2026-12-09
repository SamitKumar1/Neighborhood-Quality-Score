"""Operational transit proximity processor (INFRA-01..07 only; INFRA-08..09 excluded)."""

from typing import Any

from sqlalchemy.orm import Session

from app.geospatial.core.queries import (
    compute_geodesic_distances,
    fetch_canonical_localities,
    replace_locality_accessibility,
)


def process_transit_proximity(session: Session, persist: bool = True) -> dict[str, Any]:
    """Compute straight-line geodesic proximity to operational Metro, RRTS, and road corridors."""
    localities = fetch_canonical_localities(session)

    rows = compute_geodesic_distances(
        session,
        "transit_infrastructure",
        extra_select="t.infra_code, t.name AS infra_name, t.infra_type, t.operational_status, t.line_name",
        where_clause="t.operational_status IN ('operational', 'completed')",
    )

    if persist:
        replace_locality_accessibility(
            session,
            "transit_infrastructure",
            "transit_infrastructure_id",
            [r for r in rows if float(r["distance_km"]) <= 10.0],
        )

    summary: dict[str, Any] = {
        "methodology": "wgs84_geodesic_straight_line (not road travel time)",
        "proposed_infrastructure_excluded": ["INFRA-08", "INFRA-09"],
        "localities": {},
    }
    for loc in localities:
        loc_rows = [r for r in rows if r["locality_id"] == loc.id]
        metro = [r for r in loc_rows if r["infra_type"] == "metro_station"]
        rrts = [r for r in loc_rows if r["infra_type"] == "rrts_station"]
        dme = [r for r in loc_rows if r["infra_type"] == "expressway"]
        elevated = [r for r in loc_rows if r["infra_type"] == "elevated_road"]

        summary["localities"][loc.name] = {
            "coordinate_confidence": loc.coordinate_confidence,
            "nearest_metro_station": metro[0]["infra_name"] if metro else None,
            "nearest_metro_km": round(float(metro[0]["distance_km"]), 3) if metro else None,
            "metro_within_3km": sum(1 for r in metro if float(r["distance_km"]) <= 3.0),
            "metro_within_5km": sum(1 for r in metro if float(r["distance_km"]) <= 5.0),
            "nearest_rrts_station": rrts[0]["infra_name"] if rrts else None,
            "nearest_rrts_km": round(float(rrts[0]["distance_km"]), 3) if rrts else None,
            "nearest_expressway_km": round(float(dme[0]["distance_km"]), 3) if dme else None,
            "nearest_elevated_road_km": round(float(elevated[0]["distance_km"]), 3) if elevated else None,
        }
    return summary

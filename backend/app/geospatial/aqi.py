"""AQI station-to-locality geodesic association (keeps stations/observations/localities separate)."""

from typing import Any

from sqlalchemy.orm import Session

from app.geospatial.core.queries import (
    compute_geodesic_distances,
    fetch_canonical_localities,
    replace_locality_accessibility,
)


def process_aqi_associations(session: Session, persist: bool = True) -> dict[str, Any]:
    """Associate each canonical locality with CPCB stations via WGS84 geodesic distance."""
    localities = fetch_canonical_localities(session)

    rows = compute_geodesic_distances(
        session,
        "aqi_stations",
        extra_select="t.station_code, t.official_name, t.location_name",
    )

    if persist:
        replace_locality_accessibility(
            session,
            "aqi_station",
            "aqi_station_id",
            rows,
        )

    summary: dict[str, Any] = {"localities": {}}
    for loc in localities:
        loc_rows = [r for r in rows if r["locality_id"] == loc.id]
        nearest = loc_rows[0] if loc_rows else None
        second = loc_rows[1] if len(loc_rows) > 1 else None
        nearest_km = round(float(nearest["distance_km"]), 3) if nearest else None

        if nearest_km is None:
            coverage = "Insufficient geographic evidence"
        elif nearest_km <= 2.0:
            coverage = "Reasonable coverage"
        elif nearest_km <= 3.0:
            coverage = "Limited coverage"
        else:
            coverage = "Poor coverage (>5 km gap)" if nearest_km > 5.0 else "Poor coverage"

        summary["localities"][loc.name] = {
            "coordinate_confidence": loc.coordinate_confidence,
            "nearest_station": nearest["location_name"] if nearest else None,
            "nearest_distance_km": nearest_km,
            "second_nearest_station": second["location_name"] if second else None,
            "second_nearest_distance_km": round(float(second["distance_km"]), 3) if second else None,
            "coverage_status": coverage,
            "disclosure": (
                "Station-level 24H CPCB measurement (5 pollutants: PM2.5, PM10, NO2, SO2, NH3); "
                "not a direct in-locality street-level reading."
            ),
        }
    return summary

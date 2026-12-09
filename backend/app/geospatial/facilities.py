"""Education and Healthcare facility spatial accessibility processor."""

from typing import Any

from sqlalchemy.orm import Session

from app.geospatial.core.queries import (
    compute_geodesic_distances,
    fetch_canonical_localities,
    replace_locality_accessibility,
)


def process_facility_accessibility(session: Session, persist: bool = True) -> dict[str, Any]:
    """Compute 1/3/5 km facility counts and nearest distances for all 5 localities."""
    localities = fetch_canonical_localities(session)

    edu_rows = compute_geodesic_distances(
        session,
        "education_facilities",
        extra_select="t.facility_code, t.name AS facility_name, t.facility_type",
    )
    hc_rows = compute_geodesic_distances(
        session,
        "healthcare_facilities",
        extra_select="t.facility_code, t.name AS facility_name, t.facility_category",
    )

    if persist:
        replace_locality_accessibility(
            session,
            "education_facility",
            "education_facility_id",
            [r for r in edu_rows if float(r["distance_km"]) <= 5.0],
        )
        replace_locality_accessibility(
            session,
            "healthcare_facility",
            "healthcare_facility_id",
            [r for r in hc_rows if float(r["distance_km"]) <= 5.0],
        )

    summary: dict[str, Any] = {"localities": {}}
    for loc in localities:
        loc_edu = [r for r in edu_rows if r["locality_id"] == loc.id]
        loc_hc = [r for r in hc_rows if r["locality_id"] == loc.id]

        # Education: keep 'school' separate from college/kindergarten/university
        schools = [r for r in loc_edu if r["facility_type"] == "school"]
        edu_dist = {}
        for r in loc_edu:
            if float(r["distance_km"]) <= 5.0:
                edu_dist[r["facility_type"]] = edu_dist.get(r["facility_type"], 0) + 1

        # Healthcare: keep all categories strictly distinct
        hc_by_cat: dict[str, dict[str, Any]] = {}
        for cat in ("hospital", "clinic", "pharmacy", "doctors", "centre", "dentist", "diagnostic_laboratory"):
            cat_rows = [r for r in loc_hc if r["facility_category"] == cat]
            nearest = cat_rows[0] if cat_rows else None
            hc_by_cat[cat] = {
                "within_1km": sum(1 for r in cat_rows if float(r["distance_km"]) <= 1.0),
                "within_3km": sum(1 for r in cat_rows if float(r["distance_km"]) <= 3.0),
                "within_5km": sum(1 for r in cat_rows if float(r["distance_km"]) <= 5.0),
                "nearest_km": round(float(nearest["distance_km"]), 3) if nearest else None,
                "nearest_name": (nearest["facility_name"] or nearest["facility_code"]) if nearest else None,
            }

        nearest_school = schools[0] if schools else None
        summary["localities"][loc.name] = {
            "coordinate_confidence": loc.coordinate_confidence,
            "measurement_method": "wgs84_geodesic_straight_line",
            "education": {
                "school_within_1km": sum(1 for r in schools if float(r["distance_km"]) <= 1.0),
                "school_within_3km": sum(1 for r in schools if float(r["distance_km"]) <= 3.0),
                "school_within_5km": sum(1 for r in schools if float(r["distance_km"]) <= 5.0),
                "nearest_school_km": round(float(nearest_school["distance_km"]), 3) if nearest_school else None,
                "nearest_school_name": (nearest_school["facility_name"] or nearest_school["facility_code"]) if nearest_school else None,
                "category_distribution_5km": edu_dist,
            },
            "healthcare": hc_by_cat,
        }
    return summary

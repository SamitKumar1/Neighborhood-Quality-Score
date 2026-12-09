"""Green cover processor keeping Sentinel-2 NDVI strictly separate from OSM green spaces."""

from typing import Any

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.geospatial.core.queries import (
    compute_geodesic_distances,
    fetch_canonical_localities,
    replace_locality_accessibility,
)
from app.models.indicators import GreenCoverObservation


def process_green_cover(session: Session, persist: bool = True) -> dict[str, Any]:
    """Summarize Sentinel-2 NDVI observations separately from OSM mapped green spaces."""
    localities = fetch_canonical_localities(session)

    ndvi_rows = session.execute(
        select(GreenCoverObservation).order_by(
            GreenCoverObservation.locality_id,
            GreenCoverObservation.acquisition_date.desc(),
        )
    ).scalars().all()

    gs_rows = compute_geodesic_distances(
        session,
        "green_spaces",
        extra_select="t.space_code, t.name AS space_name, t.green_space_category, ST_GeometryType(t.geom) AS geom_type",
    )

    if persist:
        replace_locality_accessibility(
            session,
            "green_space",
            "green_space_id",
            [r for r in gs_rows if float(r["distance_km"]) <= 3.0],
        )

    summary: dict[str, Any] = {"localities": {}}
    for loc in localities:
        loc_ndvi = [
            {
                "season_tag": n.season_tag,
                "acquisition_date": n.acquisition_date.isoformat(),
                "satellite_product": n.satellite_product,
                "resolution_m": float(n.resolution_m),
                "buffer_km": float(n.buffer_km),
                "mean_ndvi": float(n.mean_ndvi) if n.mean_ndvi is not None else None,
                "veg_pct_gt_0_20": float(n.veg_pct_gt_0_20) if n.veg_pct_gt_0_20 is not None else None,
                "cloud_pct": float(n.cloud_pct) if n.cloud_pct is not None else None,
                "scene_id": n.scene_id,
            }
            for n in ndvi_rows
            if n.locality_id == loc.id
        ]

        loc_gs_1_5 = [r for r in gs_rows if r["locality_id"] == loc.id and float(r["distance_km"]) <= 1.5]
        cat_dist: dict[str, int] = {}
        for r in loc_gs_1_5:
            c = r["green_space_category"]
            cat_dist[c] = cat_dist.get(c, 0) + 1
        nearest_gs = loc_gs_1_5[0] if loc_gs_1_5 else None

        summary["localities"][loc.name] = {
            "coordinate_confidence": loc.coordinate_confidence,
            "satellite_ndvi_observations": loc_ndvi,
            "osm_green_spaces_1_5km": {
                "count": len(loc_gs_1_5),
                "nearest_km": round(float(nearest_gs["distance_km"]), 3) if nearest_gs else None,
                "nearest_name": (nearest_gs["space_name"] or nearest_gs["space_code"]) if nearest_gs else None,
                "category_distribution": cat_dist,
                "attribution": "© OpenStreetMap contributors (ODbL)",
            },
        }
    return summary

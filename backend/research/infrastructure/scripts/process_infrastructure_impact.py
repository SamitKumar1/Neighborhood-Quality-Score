"""Normalize transit/road geometries and build Project-Locality Impact metrics for Task 2.7.

Run from repository root:
    python backend/research/infrastructure/scripts/process_infrastructure_impact.py
"""

from __future__ import annotations

import json
from pathlib import Path
import geopandas as gpd
import pandas as pd
from geopy.distance import geodesic
from shapely.geometry import LineString, Point
from shapely.ops import nearest_points

LOCALITIES_JSON = Path("backend/research/aqi/processed/validated_localities.json")
RAW_STATIONS = Path("backend/research/infrastructure/data/raw/osm/transit_stations_raw.json")
RAW_ROADS = Path("backend/research/infrastructure/data/raw/osm/major_roads_raw.json")
REGISTER_CSV = Path("backend/research/infrastructure/data/raw/official/projects_register.csv")
PROCESSED = Path("backend/research/infrastructure/data/processed")

PROJECT_STATION_MAP = {
    "INFRA-01": {"Vaishali", "Kaushambi"},
    "INFRA-02": {
        "Shaheed Nagar",
        "Raj Bagh",
        "Rajendra Nagar",
        "Shyam Park",
        "Mohan Nagar",
        "Arthala",
        "Hindon River",
        "Shaheed Sthal",
    },
    "INFRA-03": {"Noida Electronic City", "Noida Sector 62", "Noida Sector 59", "Noida Sector 61"},
    "INFRA-04": {"Sahibabad", "Ghaziabad", "Guldhar"},
    "INFRA-05": {"Sahibabad", "Ghaziabad", "Guldhar"},
}


def classify_station(tags: dict) -> str:
    """Classify OSM station into RRTS, Metro, Indian_Railways, or Other."""
    name = (tags.get("name") or "").lower()
    net = (tags.get("network") or tags.get("operator") or "").lower()
    if any(k in net or k in name for k in ("rrts", "ncrtc", "namo bharat", "rapidx")):
        return "RRTS"
    if tags.get("station") == "subway" or any(
        k in net or k in name for k in ("dmrc", "delhi metro", "aqua line", "metro")
    ):
        return "Metro"
    if tags.get("railway") in {"station", "halt"}:
        return "Indian_Railways"
    return "Other"


def extract_stations(raw_data: dict) -> gpd.GeoDataFrame:
    """Extract and deduplicate Metro and RRTS stations in EPSG:4326."""
    seen: set[tuple[str, str]] = set()
    rows: list[dict] = []

    for el in raw_data.get("elements", []):
        tags = el.get("tags", {})
        if tags.get("railway") == "subway_entrance":
            continue
        raw_name = tags.get("name")
        if not raw_name:
            continue

        lat = el.get("lat") or (el.get("center") or {}).get("lat")
        lon = el.get("lon") or (el.get("center") or {}).get("lon")
        if lat is None or lon is None:
            continue

        mode = classify_station(tags)
        if mode not in {"Metro", "RRTS"}:
            continue

        canonical_name = (
            raw_name.strip()
            .replace(" RRTS", "")
            .replace(" (New Bus Adda)", "")
        )
        dedup_key = (mode, canonical_name.lower())
        if dedup_key in seen:
            continue
        seen.add(dedup_key)

        rows.append(
            {
                "osm_id": f"{el['type']}/{el['id']}",
                "station_name": canonical_name,
                "mode": mode,
                "network": tags.get("network") or tags.get("operator") or "",
                "line": tags.get("line") or tags.get("colour") or "",
                "latitude": float(lat),
                "longitude": float(lon),
                "geometry": Point(float(lon), float(lat)),
            }
        )

    return gpd.GeoDataFrame(rows, crs="EPSG:4326")


def extract_corridors(raw_roads: dict) -> gpd.GeoDataFrame:
    """Extract major road/expressway LineStrings in EPSG:4326."""
    rows: list[dict] = []
    for el in raw_roads.get("elements", []):
        if el.get("type") != "way" or not el.get("geometry"):
            continue
        tags = el.get("tags", {})
        coords = [(pt["lon"], pt["lat"]) for pt in el["geometry"]]
        if len(coords) < 2:
            continue
        rows.append(
            {
                "osm_id": f"way/{el['id']}",
                "name": tags.get("name") or tags.get("ref") or "Unnamed_Corridor",
                "highway": tags.get("highway", ""),
                "ref": tags.get("ref", ""),
                "geometry": LineString(coords),
            }
        )
    return gpd.GeoDataFrame(rows, crs="EPSG:4326")


def min_geodesic_to_lines(pt: Point, lines_gdf: gpd.GeoDataFrame) -> float | None:
    """Compute straight-line geodesic distance (km) from point to nearest road segment."""
    if lines_gdf.empty:
        return None
    dists = []
    for geom in lines_gdf.geometry:
        _, nearest_on_line = nearest_points(pt, geom)
        dists.append(geodesic((pt.y, pt.x), (nearest_on_line.y, nearest_on_line.x)).km)
    return round(min(dists), 3)


def nearest_station_in_set(
    pt: Point, stations_df: gpd.GeoDataFrame, allowed_names: set[str] | None = None
) -> tuple[str | None, float | None]:
    """Return (station_name, geodesic_km) for nearest station in optional name subset."""
    sub = stations_df if allowed_names is None else stations_df[stations_df["station_name"].isin(allowed_names)]
    if sub.empty:
        return None, None
    dists = sub.apply(
        lambda r: round(geodesic((pt.y, pt.x), (r["latitude"], r["longitude"])).km, 3),
        axis=1,
    )
    idx = dists.idxmin()
    return str(sub.loc[idx, "station_name"]), float(dists.loc[idx])


def main() -> None:
    PROCESSED.mkdir(parents=True, exist_ok=True)
    localities = json.loads(LOCALITIES_JSON.read_text(encoding="utf-8"))

    stations_gdf = extract_stations(json.loads(RAW_STATIONS.read_text(encoding="utf-8")))
    roads_gdf = extract_corridors(json.loads(RAW_ROADS.read_text(encoding="utf-8")))

    stations_gdf.to_file(PROCESSED / "transit_stations.geojson", driver="GeoJSON")
    stations_gdf.drop(columns="geometry").to_csv(PROCESSED / "transit_stations.csv", index=False)
    roads_gdf.to_file(PROCESSED / "road_corridors.geojson", driver="GeoJSON")

    dme_lines = roads_gdf[
        roads_gdf["name"].str.contains(r"Delhi\s*-?\s*Meerut Expressway", case=False, na=False)
        | roads_gdf["ref"].str.contains("NE3", case=False, na=False)
    ]
    hindon_lines = roads_gdf[roads_gdf["name"].str.contains("Hindon", case=False, na=False)]

    metro_df = stations_gdf[stations_gdf["mode"] == "Metro"].copy()
    rrts_df = stations_gdf[stations_gdf["mode"] == "RRTS"].copy()

    # 1. Locality accessibility summary
    acc_rows: list[dict] = []
    loc_points: dict[str, Point] = {}
    for loc in localities:
        name = loc["locality"]
        pt = Point(loc["longitude"], loc["latitude"])
        loc_points[name] = pt

        m_dists = metro_df.apply(
            lambda r: round(geodesic((pt.y, pt.x), (r["latitude"], r["longitude"])).km, 3),
            axis=1,
        )
        nearest_metro_name, nearest_metro_km = nearest_station_in_set(pt, metro_df)
        nearest_rrts_name, nearest_rrts_km = nearest_station_in_set(pt, rrts_df)

        acc_rows.append(
            {
                "locality": name,
                "coordinate_confidence": loc["coordinate_confidence"],
                "nearest_metro_station": nearest_metro_name,
                "nearest_metro_km": nearest_metro_km,
                "metro_within_3km": int((m_dists <= 3.0).sum()) if not metro_df.empty else 0,
                "metro_within_5km": int((m_dists <= 5.0).sum()) if not metro_df.empty else 0,
                "nearest_rrts_station": nearest_rrts_name,
                "nearest_rrts_km": nearest_rrts_km,
                "dme_ne3_nearest_km": min_geodesic_to_lines(pt, dme_lines),
                "hindon_elevated_nearest_km": min_geodesic_to_lines(pt, hindon_lines),
            }
        )

    acc_df = pd.DataFrame(acc_rows)
    acc_df.to_csv(PROCESSED / "locality_transit_accessibility.csv", index=False)
    print(acc_df.to_string(index=False))

    # 2. Many-to-many Project-Locality Impact table
    register = pd.read_csv(REGISTER_CSV)
    impact_rows: list[dict] = []
    for _, proj in register.iterrows():
        pid = proj["project_id"]
        for acc in acc_rows:
            loc = acc["locality"]
            pt = loc_points[loc]

            if pid in PROJECT_STATION_MAP:
                mode_df = rrts_df if pid in {"INFRA-04", "INFRA-05"} else metro_df
                st_name, dist = nearest_station_in_set(pt, mode_df, PROJECT_STATION_MAP[pid])
                feature = f"Nearest project station: {st_name}" if st_name else "Station not mapped"
            elif pid == "INFRA-06":
                dist = acc["hindon_elevated_nearest_km"]
                feature = "Hindon Elevated Road alignment"
            elif pid == "INFRA-07":
                dist = acc["dme_ne3_nearest_km"]
                feature = "Delhi-Meerut Expressway (NE3) alignment"
            else:
                dist = None
                feature = "Proposed corridor — alignment/DPR pending sanction"

            impact_rows.append(
                {
                    "project_id": pid,
                    "project_name": proj["project_name"],
                    "project_status": proj["project_status"],
                    "score_bucket": proj["score_bucket"],
                    "actual_completion_date": proj["actual_completion_date"],
                    "locality": loc,
                    "reference_feature": feature,
                    "straight_line_km": dist,
                    "eligible_for_current_score": proj["project_status"] in {"Operational", "Completed"},
                }
            )

    pd.DataFrame(impact_rows).to_csv(
        PROCESSED / "project_locality_impact_sample.csv", index=False
    )
    print(f"\nSaved {len(impact_rows)} project-locality links -> project_locality_impact_sample.csv")


if __name__ == "__main__":
    main()
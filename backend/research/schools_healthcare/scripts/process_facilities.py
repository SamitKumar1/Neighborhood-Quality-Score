"""Normalize OSM Education & Healthcare facilities, generate GeoJSONs (EPSG:4326),
compute preliminary geodesic accessibility metrics, and produce data_quality_report.csv.

Reads:
  - backend/research/aqi/processed/validated_localities.json
  - backend/research/schools_healthcare/data/raw/osm/education/*.json
  - backend/research/schools_healthcare/data/raw/osm/healthcare/*.json
  - backend/research/schools_healthcare/data/raw/up_education/samagra_shiksha_ghaziabad_schools.json

Outputs (under backend/research/schools_healthcare/data/processed/):
  - schools.csv
  - healthcare_facilities.csv
  - schools.geojson
  - healthcare_facilities.geojson
  - facilities_combined.geojson
  - facility_accessibility_sample.csv
  - data_quality_report.csv

Run from repository root:
    python3 backend/research/schools_healthcare/scripts/process_facilities.py
"""

import json
import math
from pathlib import Path
import geopandas as gpd
import pandas as pd
from pyproj import Geod
from shapely.geometry import Point


LOCALITIES_JSON = Path("backend/research/aqi/processed/validated_localities.json")
RAW_EDU_DIR = Path("backend/research/schools_healthcare/data/raw/osm/education")
RAW_HC_DIR = Path("backend/research/schools_healthcare/data/raw/osm/healthcare")
SAMAGRA_JSON = Path("backend/research/schools_healthcare/data/raw/up_education/samagra_shiksha_ghaziabad_schools.json")
INTERIM_DIR = Path("backend/research/schools_healthcare/data/interim/extracted")
PROCESSED_DIR = Path("backend/research/schools_healthcare/data/processed")

GEOD = Geod(ellps="WGS84")
OSM_ATTR = "© OpenStreetMap contributors (ODbL)"


def valid_coord(lat, lon) -> bool:
    if lat is None or lon is None:
        return False
    try:
        la, lo = float(lat), float(lon)
    except (TypeError, ValueError):
        return False
    return math.isfinite(la) and math.isfinite(lo) and -90.0 <= la <= 90.0 and -180.0 <= lo <= 180.0


def build_address(tags: dict) -> str | None:
    parts = [
        tags.get("addr:housenumber"),
        tags.get("addr:street"),
        tags.get("addr:suburb") or tags.get("addr:neighbourhood"),
        tags.get("addr:city"),
        tags.get("addr:postcode"),
    ]
    cleaned = [str(p).strip() for p in parts if p]
    if cleaned:
        return ", ".join(cleaned)
    return tags.get("addr:full")


def geodesic_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    _, _, dist_m = GEOD.inv(lon1, lat1, lon2, lat2)
    return dist_m / 1000.0


def load_osm_folder(folder: Path, localities: list[dict]) -> tuple[dict, dict]:
    """Load and deduplicate OSM elements by (type, id) across 5 km locality buffers."""
    unique = {}
    stats = {"raw_elements_total": 0, "invalid_coords": 0, "buffer_overlap_dups": 0}

    for loc in localities:
        slug = loc["locality"].strip().lower().replace(" ", "_")
        fpath = folder / f"{slug}_5km.json"
        if not fpath.exists():
            continue
        data = json.loads(fpath.read_text(encoding="utf-8"))
        ts = data.get("osm3s", {}).get("timestamp_osm_base")
        for el in data.get("elements", []):
            stats["raw_elements_total"] += 1
            osm_type = el.get("type")
            osm_id = el.get("id")
            key = (osm_type, osm_id)

            lat = el.get("lat") if osm_type == "node" else el.get("center", {}).get("lat")
            lon = el.get("lon") if osm_type == "node" else el.get("center", {}).get("lon")
            if not valid_coord(lat, lon):
                stats["invalid_coords"] += 1
                continue

            if key in unique:
                stats["buffer_overlap_dups"] += 1
                unique[key]["search_buffers"].add(loc["locality"])
                continue

            unique[key] = {
                "osm_type": osm_type,
                "osm_id": osm_id,
                "lat": float(lat),
                "lon": float(lon),
                "tags": el.get("tags", {}),
                "source_updated_at": ts,
                "search_buffers": {loc["locality"]},
            }
    return unique, stats


def nearest_locality(lat: float, lon: float, localities: list[dict]) -> str:
    best_name, best_d = "", float("inf")
    for loc in localities:
        d = geodesic_km(lat, lon, loc["latitude"], loc["longitude"])
        if d < best_d:
            best_d = d
            best_name = loc["locality"]
    return best_name


def normalize_schools(unique_edu: dict, localities: list[dict]) -> pd.DataFrame:
    rows = []
    for (osm_type, osm_id), item in sorted(unique_edu.items()):
        t = item["tags"]
        amenity = t.get("amenity")
        rows.append({
            "facility_id": f"osm_{osm_type}_{osm_id}",
            "facility_name": t.get("name"),
            "school_id": t.get("ref:udise") or t.get("ref"),
            "facility_type": amenity,
            "school_category": t.get("school") or t.get("isced:level"),
            "education_level": t.get("grades") or t.get("education") or t.get("isced:level"),
            "ownership": t.get("operator:type"),
            "latitude": item["lat"],
            "longitude": item["lon"],
            "address": build_address(t),
            "locality_reference": nearest_locality(item["lat"], item["lon"], localities),
            "source": "OpenStreetMap (Overpass API)",
            "source_id": f"{osm_type}/{osm_id}",
            "source_updated_at": item["source_updated_at"],
            "verification_status": "OSM_unverified_official",
        })
    return pd.DataFrame(rows)


def normalize_healthcare(unique_hc: dict, localities: list[dict]) -> pd.DataFrame:
    rows = []
    for (osm_type, osm_id), item in sorted(unique_hc.items()):
        t = item["tags"]
        amenity = t.get("amenity")
        hc_tag = t.get("healthcare")
        # Keep hospital, clinic, doctors, dentist, pharmacy, laboratory distinct
        if amenity in ("hospital", "clinic", "doctors", "dentist", "pharmacy"):
            ftype = amenity
        elif hc_tag in ("hospital", "clinic", "doctor", "centre", "pharmacy", "laboratory"):
            ftype = "doctors" if hc_tag == "doctor" else ("diagnostic_laboratory" if hc_tag == "laboratory" else hc_tag)
        else:
            ftype = amenity or hc_tag

        rows.append({
            "facility_id": f"osm_{osm_type}_{osm_id}",
            "facility_name": t.get("name"),
            "facility_type": ftype,
            "facility_subtype": hc_tag if hc_tag and hc_tag != ftype else t.get("emergency"),
            "ownership": t.get("operator:type"),
            "speciality": t.get("healthcare:speciality"),
            "capacity": t.get("beds") or t.get("healthcare:capacity"),
            "latitude": item["lat"],
            "longitude": item["lon"],
            "address": build_address(t),
            "locality_reference": nearest_locality(item["lat"], item["lon"], localities),
            "source": "OpenStreetMap (Overpass API)",
            "source_id": f"{osm_type}/{osm_id}",
            "source_updated_at": item["source_updated_at"],
            "verification_status": "OSM_unverified_official",
        })
    return pd.DataFrame(rows)


def check_cross_source_schools(df_schools: pd.DataFrame) -> None:
    """Identify potential name matches between OSM schools and official Samagra Shiksha list."""
    if not SAMAGRA_JSON.exists():
        return
    samagra = json.loads(SAMAGRA_JSON.read_text(encoding="utf-8"))
    sam_names = {s["school_name"].lower(): s for s in samagra if s.get("school_name")}
    matches = []
    for _, row in df_schools.iterrows():
        name = str(row["facility_name"] or "").strip().lower()
        if not name:
            continue
        for s_name, s_obj in sam_names.items():
            if len(name) >= 6 and (name in s_name or s_name in name):
                matches.append({
                    "osm_facility_id": row["facility_id"],
                    "osm_name": row["facility_name"],
                    "samagra_udise_code": s_obj["udise_code"],
                    "samagra_name": s_obj["school_name"],
                    "samagra_block": s_obj["block_name"],
                    "note": "Name-similarity candidate only; requires manual/coordinate verification",
                })
                break
    INTERIM_DIR.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(matches).to_csv(INTERIM_DIR / "school_cross_source_candidates.csv", index=False)
    print(f"Cross-source school name candidates (OSM vs Samagra Shiksha): {len(matches)}")


def compute_accessibility(df_edu: pd.DataFrame, df_hc: pd.DataFrame, localities: list[dict]) -> pd.DataFrame:
    """Compute preliminary geodesic straight-line counts (1, 3, 5 km) and nearest distances."""
    categories = [
        ("school", df_edu),
        ("hospital", df_hc[df_hc["facility_type"] == "hospital"]),
        ("clinic", df_hc[df_hc["facility_type"].isin(["clinic", "doctors", "centre"])]),
        ("pharmacy", df_hc[df_hc["facility_type"] == "pharmacy"]),
    ]
    rows = []
    for loc in localities:
        loc_name = loc["locality"]
        lat0, lon0 = loc["latitude"], loc["longitude"]
        for cat_name, sub in categories:
            dists = []
            for _, r in sub.iterrows():
                d = geodesic_km(lat0, lon0, r["latitude"], r["longitude"])
                name = r["facility_name"]
                if pd.isna(name) or not str(name).strip():
                    name = r["facility_id"]
                dists.append((d, name))
            dists.sort(key=lambda x: x[0])
            nearest_d = round(dists[0][0], 3) if dists else None
            nearest_nm = dists[0][1] if dists else None
            for rad in (1, 3, 5):
                cnt = sum(1 for d, _ in dists if d <= rad)
                rows.append({
                    "locality": loc_name,
                    "locality_latitude": lat0,
                    "locality_longitude": lon0,
                    "locality_coordinate_confidence": loc["coordinate_confidence"],
                    "facility_category": cat_name,
                    "radius_km": rad,
                    "facility_count": cnt,
                    "nearest_distance_km": nearest_d,
                    "nearest_facility_name": nearest_nm,
                    "measurement_type": "preliminary_geodesic_point_buffer",
                    "source": OSM_ATTR,
                })
    return pd.DataFrame(rows)


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    localities = json.loads(LOCALITIES_JSON.read_text(encoding="utf-8"))

    unique_edu, edu_stats = load_osm_folder(RAW_EDU_DIR, localities)
    unique_hc, hc_stats = load_osm_folder(RAW_HC_DIR, localities)

    df_edu = normalize_schools(unique_edu, localities)
    df_hc = normalize_healthcare(unique_hc, localities)

    df_edu.to_csv(PROCESSED_DIR / "schools.csv", index=False)
    df_hc.to_csv(PROCESSED_DIR / "healthcare_facilities.csv", index=False)

    # GeoJSON outputs in WGS84 / EPSG:4326
    gdf_edu = gpd.GeoDataFrame(
        df_edu,
        geometry=[Point(xy) for xy in zip(df_edu["longitude"], df_edu["latitude"])],
        crs="EPSG:4326",
    )
    gdf_hc = gpd.GeoDataFrame(
        df_hc,
        geometry=[Point(xy) for xy in zip(df_hc["longitude"], df_hc["latitude"])],
        crs="EPSG:4326",
    )
    gdf_edu.to_file(PROCESSED_DIR / "schools.geojson", driver="GeoJSON")
    gdf_hc.to_file(PROCESSED_DIR / "healthcare_facilities.geojson", driver="GeoJSON")

    gdf_edu_c = gdf_edu.assign(domain="education")
    gdf_hc_c = gdf_hc.assign(domain="healthcare")
    gdf_combined = pd.concat([gdf_edu_c, gdf_hc_c], ignore_index=True)
    gpd.GeoDataFrame(gdf_combined, geometry="geometry", crs="EPSG:4326").to_file(
        PROCESSED_DIR / "facilities_combined.geojson", driver="GeoJSON"
    )

    check_cross_source_schools(df_edu)

    df_acc = compute_accessibility(df_edu, df_hc, localities)
    df_acc.to_csv(PROCESSED_DIR / "facility_accessibility_sample.csv", index=False)

    # Data quality report
    dq = [
        {"dataset": "schools.csv", "metric": "raw_osm_elements_across_buffers", "value": edu_stats["raw_elements_total"]},
        {"dataset": "schools.csv", "metric": "buffer_overlap_duplicates_removed", "value": edu_stats["buffer_overlap_dups"]},
        {"dataset": "schools.csv", "metric": "invalid_coordinates_removed", "value": edu_stats["invalid_coords"]},
        {"dataset": "schools.csv", "metric": "unique_facilities_retained", "value": len(df_edu)},
        {"dataset": "schools.csv", "metric": "missing_facility_name", "value": int(df_edu["facility_name"].isna().sum())},
        {"dataset": "schools.csv", "metric": "missing_ownership", "value": int(df_edu["ownership"].isna().sum())},
        {"dataset": "schools.csv", "metric": "missing_education_level", "value": int(df_edu["education_level"].isna().sum())},
        {"dataset": "healthcare_facilities.csv", "metric": "raw_osm_elements_across_buffers", "value": hc_stats["raw_elements_total"]},
        {"dataset": "healthcare_facilities.csv", "metric": "buffer_overlap_duplicates_removed", "value": hc_stats["buffer_overlap_dups"]},
        {"dataset": "healthcare_facilities.csv", "metric": "invalid_coordinates_removed", "value": hc_stats["invalid_coords"]},
        {"dataset": "healthcare_facilities.csv", "metric": "unique_facilities_retained", "value": len(df_hc)},
        {"dataset": "healthcare_facilities.csv", "metric": "missing_facility_name", "value": int(df_hc["facility_name"].isna().sum())},
        {"dataset": "healthcare_facilities.csv", "metric": "missing_ownership", "value": int(df_hc["ownership"].isna().sum())},
        {"dataset": "healthcare_facilities.csv", "metric": "missing_capacity_beds", "value": int(df_hc["capacity"].isna().sum())},
    ]
    pd.DataFrame(dq).to_csv(PROCESSED_DIR / "data_quality_report.csv", index=False)

    print(f"Unique schools: {len(df_edu)} | Unique healthcare: {len(df_hc)}")
    print("School types:", df_edu["facility_type"].value_counts().to_dict())
    print("Healthcare types:", df_hc["facility_type"].value_counts().to_dict())
    print("\nAccessibility sample (nearest distances km):")
    print(df_acc[df_acc["radius_km"] == 1][["locality", "facility_category", "facility_count", "nearest_distance_km", "nearest_facility_name"]].to_string(index=False))


if __name__ == "__main__":
    main()

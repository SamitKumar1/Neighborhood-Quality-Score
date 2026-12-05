"""Compute Sentinel-2 NDVI, ESA WorldCover, and OSM park metrics across all 5 localities.

Run from repository root:
    python backend/research/green_cover/scripts/compute_green_cover_sample.py
"""

from __future__ import annotations

import io
import json
from pathlib import Path
import geopandas as gpd
import httpx
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from shapely.geometry import Point, Polygon

LOCALITIES_JSON = Path("backend/research/aqi/processed/validated_localities.json")
RAW_STAC_DIR = Path("backend/research/green_cover/data/raw/stac")
RAW_OSM_DIR = Path("backend/research/green_cover/data/raw/osm")
RAW_S2_DIR = Path("backend/research/green_cover/data/raw/sentinel2")
RAW_WC_DIR = Path("backend/research/green_cover/data/raw/worldcover")
PROCESSED_DIR = Path("backend/research/green_cover/data/processed")
DOCS_DIR = Path("backend/research/green_cover/docs")

TITILER_FEATURE_NPY = "https://planetarycomputer.microsoft.com/api/data/v1/item/feature.npy"
UTM_EPSG = 32643
BUFFER_KM = 1.5

# Sentinel-2 SCL classes to exclude: 0=no_data, 1=saturated, 3=cloud_shadow,
# 8=cloud_medium, 9=cloud_high, 10=thin_cirrus, 11=snow
INVALID_SCL = {0, 1, 3, 8, 9, 10, 11}

WORLDCOVER_CLASSES = {
    10: "tree_cover_pct",
    20: "shrubland_pct",
    30: "grassland_pct",
    40: "cropland_pct",
    50: "built_up_pct",
    60: "bare_sparse_pct",
    80: "water_pct",
}


def slugify(name: str) -> str:
    return name.strip().lower().replace(" ", "_")


def build_locality_buffers(radius_km: float) -> gpd.GeoDataFrame:
    localities = json.loads(LOCALITIES_JSON.read_text(encoding="utf-8"))
    rows = [
        {
            "locality": loc["locality"],
            "confidence": loc["coordinate_confidence"],
            "geometry": Point(loc["longitude"], loc["latitude"]),
        }
        for loc in localities
    ]
    gdf = gpd.GeoDataFrame(rows, crs="EPSG:4326").to_crs(epsg=UTM_EPSG)
    gdf["geometry"] = gdf.geometry.buffer(radius_km * 1000.0)
    gdf = gdf.to_crs(epsg=4326)
    gdf["buffer_km"] = radius_km
    return gdf


def select_comparable_scenes(s2_items: list[dict]) -> list[dict]:
    """Pick 1 latest post-monsoon (Oct-Nov), 1 summer (Apr-May), and 1 historical (2021) scene."""
    df = pd.DataFrame(
        [
            {
                "id": it["id"],
                "datetime": pd.to_datetime(it["properties"]["datetime"]),
                "cloud": it["properties"].get("eo:cloud_cover", 100.0),
                "baseline": float(it["properties"].get("s2:processing_baseline", "0") or 0),
                "tile": it["properties"].get("s2:mgrs_tile"),
            }
            for it in s2_items
        ]
    )
    df = df[df["tile"] == "43RGM"].copy()
    picks = []
    # Latest post-monsoon (2026 Oct-Nov)
    c1 = df[(df["datetime"].dt.year >= 2025) & (df["datetime"].dt.month.isin([10, 11]))].sort_values(["datetime", "cloud"], ascending=[False, True])
    if not c1.empty:
        picks.append(("latest_post_monsoon", c1.iloc[0].to_dict()))
    # Recent dry summer (2025/2026 Apr-May)
    c2 = df[(df["datetime"].dt.year >= 2025) & (df["datetime"].dt.month.isin([4, 5]))].sort_values(["cloud", "datetime"])
    if not c2.empty:
        picks.append(("recent_summer", c2.iloc[0].to_dict()))
    # Historical baseline (2021 Oct-Nov, pre-04.00 baseline)
    c3 = df[(df["datetime"].dt.year == 2021) & (df["datetime"].dt.month.isin([10, 11]))].sort_values("cloud")
    if not c3.empty:
        picks.append(("historical_2021_post_monsoon", c3.iloc[0].to_dict()))
    return picks


def fetch_feature_npy(collection: str, item_id: str, assets: list[str], geom_mapping: dict, cache_path: Path) -> np.ndarray:
    if cache_path.exists():
        return np.load(cache_path)
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    feat = {"type": "Feature", "properties": {}, "geometry": geom_mapping}
    with httpx.Client(timeout=60.0) as client:
        resp = client.post(
            TITILER_FEATURE_NPY,
            params={"collection": collection, "item": item_id, "assets": assets, "max_size": 1024},
            json=feat,
        )
        resp.raise_for_status()
    arr = np.load(io.BytesIO(resp.content))
    np.save(cache_path, arr)
    return arr


def compute_ndvi_stats(arr: np.ndarray, baseline: float) -> dict:
    # arr shape: (4, H, W) -> [B04, B08, SCL, validity_mask]
    b04 = arr[0].astype(np.float32)
    b08 = arr[1].astype(np.float32)
    scl = arr[2]
    in_poly = arr[3] > 0

    if baseline >= 4.0:
        b04 = np.maximum(b04 - 1000.0, 0.0)
        b08 = np.maximum(b08 - 1000.0, 0.0)

    cloud_or_bad = np.isin(scl, list(INVALID_SCL))
    valid = in_poly & (~cloud_or_bad) & ((b08 + b04) > 0)

    total_poly_px = int(in_poly.sum())
    valid_px = int(valid.sum())
    ndvi = (b08[valid] - b04[valid]) / (b08[valid] + b04[valid])

    return {
        "poly_pixels": total_poly_px,
        "valid_pixels": valid_px,
        "masked_cloud_pct": round(100.0 * (1.0 - valid_px / max(total_poly_px, 1)), 2),
        "mean_ndvi": round(float(np.mean(ndvi)), 4),
        "median_ndvi": round(float(np.median(ndvi)), 4),
        "std_ndvi": round(float(np.std(ndvi)), 4),
        "veg_pct_gt_0_20": round(float(100.0 * np.mean(ndvi > 0.20)), 2),
        "dense_veg_pct_gt_0_30": round(float(100.0 * np.mean(ndvi > 0.30)), 2),
        "very_dense_pct_gt_0_40": round(float(100.0 * np.mean(ndvi > 0.40)), 2),
    }


def compute_worldcover_stats(arr: np.ndarray) -> dict:
    # arr shape: (2, H, W) -> [map, validity_mask]
    lc = arr[0][arr[1] > 0]
    total = max(len(lc), 1)
    return {col: round(float(100.0 * np.sum(lc == code) / total), 2) for code, col in WORLDCOVER_CLASSES.items()}


def compute_osm_green_stats(locality: str, buffer_geom_wgs84) -> dict:
    raw_file = RAW_OSM_DIR / f"green_{slugify(locality)}_3km.json"
    data = json.loads(raw_file.read_text(encoding="utf-8"))
    polys = []
    park_polys = []
    for el in data.get("elements", []):
        tags = el.get("tags", {})
        geom = el.get("geometry")
        if not geom or len(geom) < 3:
            continue
        coords = [(pt["lon"], pt["lat"]) for pt in geom]
        if coords[0] != coords[-1]:
            coords.append(coords[0])
        poly = Polygon(coords)
        if not poly.is_valid:
            poly = poly.buffer(0)
        if poly.is_empty:
            continue
        polys.append(poly)
        if tags.get("leisure") in {"park", "garden", "recreation_ground", "nature_reserve"}:
            park_polys.append(poly)

    buf_gdf = gpd.GeoDataFrame(geometry=[buffer_geom_wgs84], crs="EPSG:4326").to_crs(epsg=UTM_EPSG)
    buf_utm = buf_gdf.geometry.iloc[0]
    buf_area_m2 = buf_utm.area

    def clipped_area_pct(poly_list: list) -> tuple[int, float]:
        if not poly_list:
            return 0, 0.0
        g = gpd.GeoDataFrame(geometry=poly_list, crs="EPSG:4326").to_crs(epsg=UTM_EPSG)
        clipped = g.geometry.intersection(buf_utm)
        clipped = clipped[~clipped.is_empty]
        if clipped.empty:
            return 0, 0.0
        union_area = clipped.union_all().area
        return len(clipped), round(100.0 * union_area / buf_area_m2, 2)

    all_cnt, all_pct = clipped_area_pct(polys)
    park_cnt, park_pct = clipped_area_pct(park_polys)
    return {
        "osm_parks_in_buffer": park_cnt,
        "osm_park_area_pct": park_pct,
        "osm_all_green_in_buffer": all_cnt,
        "osm_all_green_area_pct": all_pct,
    }


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_DIR.mkdir(parents=True, exist_ok=True)

    buffers = build_locality_buffers(BUFFER_KM)
    buffers.to_file(PROCESSED_DIR / "locality_analysis_buffers.geojson", driver="GeoJSON")

    s2_items = json.loads((RAW_STAC_DIR / "sentinel2_l2a_catalog.json").read_text(encoding="utf-8"))
    wc_items = json.loads((RAW_STAC_DIR / "esa_worldcover_catalog.json").read_text(encoding="utf-8"))
    wc_2021 = next(it for it in wc_items if "2021" in it["id"])

    selected_scenes = select_comparable_scenes(s2_items)
    ndvi_rows = []
    comp_rows = []

    for _, row in buffers.iterrows():
        loc = row["locality"]
        slug = slugify(loc)
        geom_map = row.geometry.__geo_interface__

        for season_tag, sc in selected_scenes:
            cache = RAW_S2_DIR / f"{slug}_{season_tag}_{sc['id']}.npy"
            arr = fetch_feature_npy("sentinel-2-l2a", sc["id"], ["B04", "B08", "SCL"], geom_map, cache)
            stats = compute_ndvi_stats(arr, sc["baseline"])
            ndvi_rows.append(
                {
                    "locality": loc,
                    "coordinate_confidence": row["confidence"],
                    "buffer_km": BUFFER_KM,
                    "season_tag": season_tag,
                    "scene_id": sc["id"],
                    "acquisition_date": sc["datetime"].strftime("%Y-%m-%d"),
                    "processing_baseline": sc["baseline"],
                    "scene_cloud_pct": round(sc["cloud"], 3),
                    **stats,
                }
            )

        wc_cache = RAW_WC_DIR / f"{slug}_{wc_2021['id']}.npy"
        wc_arr = fetch_feature_npy("esa-worldcover", wc_2021["id"], ["map"], geom_map, wc_cache)
        wc_stats = compute_worldcover_stats(wc_arr)
        osm_stats = compute_osm_green_stats(loc, row.geometry)
        comp_rows.append({"locality": loc, "coordinate_confidence": row["confidence"], **wc_stats, **osm_stats})

    ndvi_df = pd.DataFrame(ndvi_rows)
    comp_df = pd.DataFrame(comp_rows)
    ndvi_df.to_csv(PROCESSED_DIR / "green_cover_ndvi_sample.csv", index=False)
    comp_df.to_csv(PROCESSED_DIR / "green_cover_lulc_osm_comparison.csv", index=False)

    latest = ndvi_df[ndvi_df["season_tag"] == "latest_post_monsoon"].merge(comp_df, on=["locality", "coordinate_confidence"])
    latest.to_csv(PROCESSED_DIR / "green_cover_locality_summary.csv", index=False)
    print(latest[["locality", "mean_ndvi", "veg_pct_gt_0_20", "tree_cover_pct", "grassland_pct", "osm_park_area_pct"]])

    # Quick comparison chart
    ax = latest.set_index("locality")[["veg_pct_gt_0_20", "tree_cover_pct", "osm_park_area_pct"]].plot(kind="bar", figsize=(9, 4.5))
    ax.set_ylabel("Coverage (%) within 1.5 km buffer")
    ax.set_title("Task 2.5 Validation: Sentinel-2 NDVI > 0.20 vs WorldCover Trees vs OSM Parks")
    plt.xticks(rotation=20, ha="right")
    plt.tight_layout()
    plt.savefig(DOCS_DIR / "ndvi_comparison_chart.png", dpi=150)
    plt.close()


if __name__ == "__main__":
    main()
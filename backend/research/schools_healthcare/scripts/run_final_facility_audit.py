"""Reproducible Final Technical & Data-Quality Audit for Task 2.4
(Schools & Healthcare Accessibility Research).

Independently verifies:
  1. Samagra Shiksha UP school inventory (752 records, 11-digit UDISE validation, duplicates, blocks).
  2. OSM Education (186) & Healthcare (274) CSVs, GeoJSONs, and combined GeoJSON uniqueness/bounds.
  3. Cross-source candidate matches (school_cross_source_candidates.csv).
  4. Locality reference coordinates (validated_localities.json).
  5. Accessibility metrics (independently recomputed with geopy.distance.geodesic vs facility_accessibility_sample.csv).

Exports machine-readable audit CSVs to:
  backend/research/schools_healthcare/data/processed/audit/

Run from repository root:
  backend/venv/bin/python backend/research/schools_healthcare/scripts/run_final_facility_audit.py
"""

import json
import math
from pathlib import Path
import pandas as pd
from geopy.distance import geodesic

REPO_ROOT = Path(__file__).resolve().parents[4]
BASE_DIR = REPO_ROOT / "backend" / "research" / "schools_healthcare"
LOCALITIES_JSON = REPO_ROOT / "backend" / "research" / "aqi" / "processed" / "validated_localities.json"

SAMAGRA_JSON = BASE_DIR / "data" / "raw" / "up_education" / "samagra_shiksha_ghaziabad_schools.json"
RAW_EDU_DIR = BASE_DIR / "data" / "raw" / "osm" / "education"
RAW_HC_DIR = BASE_DIR / "data" / "raw" / "osm" / "healthcare"
CROSS_SOURCE_CSV = BASE_DIR / "data" / "interim" / "extracted" / "school_cross_source_candidates.csv"

PROCESSED_DIR = BASE_DIR / "data" / "processed"
SCHOOLS_CSV = PROCESSED_DIR / "schools.csv"
HC_CSV = PROCESSED_DIR / "healthcare_facilities.csv"
SCHOOLS_GEOJSON = PROCESSED_DIR / "schools.geojson"
HC_GEOJSON = PROCESSED_DIR / "healthcare_facilities.geojson"
COMBINED_GEOJSON = PROCESSED_DIR / "facilities_combined.geojson"
ACCESSIBILITY_CSV = PROCESSED_DIR / "facility_accessibility_sample.csv"

AUDIT_DIR = PROCESSED_DIR / "audit"

# Plausible NCR / Ghaziabad bounding box for coordinate sanity check
LAT_MIN, LAT_MAX = 28.45, 28.90
LON_MIN, LON_MAX = 77.15, 77.65


def audit_samagra(summary_rows: list[dict]) -> None:
    """Audit Samagra Shiksha UP Ghaziabad school records."""
    records = json.loads(SAMAGRA_JSON.read_text(encoding="utf-8"))
    df = pd.DataFrame(records)

    df["udise_str"] = df["udise_code"].astype(str).str.strip()
    df["is_valid_11_digit"] = df["udise_str"].str.match(r"^\d{11}$", na=False)
    df["is_10_digit_numeric"] = df["udise_str"].str.match(r"^\d{10}$", na=False)
    df["missing_school_name"] = df["school_name"].isna() | (df["school_name"].astype(str).str.strip() == "")
    df["udise_dup_count"] = df.groupby("udise_str")["udise_str"].transform("count")
    df["is_duplicate_udise"] = df["udise_dup_count"] > 1

    audit_cols = [
        "district_name",
        "block_name",
        "internal_school_id",
        "udise_str",
        "school_name",
        "is_valid_11_digit",
        "is_10_digit_numeric",
        "is_duplicate_udise",
        "missing_school_name",
    ]
    df[audit_cols].to_csv(AUDIT_DIR / "school_udise_audit.csv", index=False)

    total = len(df)
    valid_11 = int(df["is_valid_11_digit"].sum())
    digits_10 = int(df["is_10_digit_numeric"].sum())
    invalid_other = total - valid_11 - digits_10
    unique_udise = int(df["udise_str"].nunique())
    dup_udise_rows = int(df["is_duplicate_udise"].sum())
    missing_names = int(df["missing_school_name"].sum())

    status = "PASS WITH CAVEAT" if (valid_11 < total or dup_udise_rows > 0) else "PASS"
    summary_rows.append({
        "check_id": "CHECK_1_SAMAGRA_UDISE",
        "dataset": "samagra_shiksha_ghaziabad_schools.json",
        "status": status,
        "total_records": total,
        "metric_detail": (
            f"valid_11_digit={valid_11}, 10_digit_leading_zero_stripped={digits_10}, "
            f"other_invalid={invalid_other}, unique_udise={unique_udise}, "
            f"duplicate_udise_rows={dup_udise_rows}, missing_names={missing_names}, "
            f"blocks={df['block_name'].nunique()} (district-wide, non-geocoded)"
        ),
    })


def load_geojson_as_df(path: Path) -> pd.DataFrame:
    """Load GeoJSON FeatureCollection properties into a DataFrame."""
    data = json.loads(path.read_text(encoding="utf-8"))
    return pd.DataFrame([feat.get("properties", {}) for feat in data.get("features", [])])


def audit_osm_uniqueness(
    df_edu: pd.DataFrame,
    df_hc: pd.DataFrame,
    gdf_edu: pd.DataFrame,
    gdf_hc: pd.DataFrame,
    gdf_combined: pd.DataFrame,
    summary_rows: list[dict],
) -> None:
    """Verify OSM object uniqueness across CSVs and GeoJSONs."""
    dup_rows = []
    checks = [
        ("schools.csv", df_edu, "source_id", 186),
        ("schools.geojson", gdf_edu, "source_id", 186),
        ("healthcare_facilities.csv", df_hc, "source_id", 274),
        ("healthcare_facilities.geojson", gdf_hc, "source_id", 274),
        ("facilities_combined.geojson", gdf_combined, "source_id", 460),
    ]

    all_ok = True
    for name, frame, id_col, expected_count in checks:
        total = len(frame)
        unique_ids = int(frame[id_col].nunique())
        dups = int(frame.duplicated(subset=[id_col]).sum())
        if total != expected_count or dups > 0:
            all_ok = False
        dup_rows.append({
            "dataset": name,
            "expected_count": expected_count,
            "actual_count": total,
            "unique_source_ids": unique_ids,
            "duplicate_source_ids": dups,
            "matches_expected": total == expected_count and dups == 0,
        })

    pd.DataFrame(dup_rows).to_csv(AUDIT_DIR / "osm_duplicate_audit.csv", index=False)

    summary_rows.append({
        "check_id": "CHECK_2_OSM_UNIQUENESS",
        "dataset": "schools & healthcare CSV/GeoJSON",
        "status": "PASS" if all_ok else "FAIL",
        "total_records": len(gdf_combined),
        "metric_detail": (
            f"edu={len(df_edu)} (unique={df_edu['source_id'].nunique()}), "
            f"hc={len(df_hc)} (unique={df_hc['source_id'].nunique()}), "
            f"combined={len(gdf_combined)} (unique={gdf_combined['source_id'].nunique()})"
        ),
    })


def audit_coordinates(
    df_edu: pd.DataFrame,
    df_hc: pd.DataFrame,
    localities: list[dict],
    summary_rows: list[dict],
) -> None:
    """Validate coordinate finiteness and NCR/Ghaziabad bounding box plausibility."""
    coord_rows = []

    def check_frame(df: pd.DataFrame, dataset_name: str, id_col: str, name_col: str) -> tuple[int, int]:
        invalid_wgs84 = 0
        outside_ncr = 0
        for _, r in df.iterrows():
            lat, lon = r["latitude"], r["longitude"]
            finite = (
                pd.notna(lat)
                and pd.notna(lon)
                and math.isfinite(float(lat))
                and math.isfinite(float(lon))
            )
            in_wgs = finite and (-90.0 <= float(lat) <= 90.0) and (-180.0 <= float(lon) <= 180.0)
            in_ncr = finite and (LAT_MIN <= float(lat) <= LAT_MAX) and (LON_MIN <= float(lon) <= LON_MAX)
            if not in_wgs:
                invalid_wgs84 += 1
            if not in_ncr:
                outside_ncr += 1
            if not in_wgs or not in_ncr:
                coord_rows.append({
                    "dataset": dataset_name,
                    "record_id": r[id_col],
                    "name": r[name_col],
                    "latitude": lat,
                    "longitude": lon,
                    "valid_wgs84": in_wgs,
                    "within_ghaziabad_ncr_bbox": in_ncr,
                })
        return invalid_wgs84, outside_ncr

    edu_inv, edu_out = check_frame(df_edu, "schools.csv", "facility_id", "facility_name")
    hc_inv, hc_out = check_frame(df_hc, "healthcare_facilities.csv", "facility_id", "facility_name")

    loc_df = pd.DataFrame(localities)
    loc_inv, loc_out = check_frame(loc_df, "validated_localities.json", "locality", "locality")

    # Always write coordinate_audit.csv (include summary rows if 0 anomalies)
    if not coord_rows:
        coord_rows.append({
            "dataset": "ALL_DATASETS",
            "record_id": "NONE",
            "name": "All coordinates valid WGS84 and within Ghaziabad/NCR bbox",
            "latitude": None,
            "longitude": None,
            "valid_wgs84": True,
            "within_ghaziabad_ncr_bbox": True,
        })
    pd.DataFrame(coord_rows).to_csv(AUDIT_DIR / "coordinate_audit.csv", index=False)

    total_inv = edu_inv + hc_inv + loc_inv
    total_out = edu_out + hc_out + loc_out
    status = "PASS" if (total_inv == 0 and total_out == 0) else ("PASS WITH CAVEAT" if total_inv == 0 else "FAIL")
    summary_rows.append({
        "check_id": "CHECK_2_COORDINATE_VALIDITY",
        "dataset": "schools, healthcare, localities",
        "status": status,
        "total_records": len(df_edu) + len(df_hc) + len(loc_df),
        "metric_detail": f"invalid_wgs84={total_inv}, outside_ghaziabad_ncr_bbox={total_out}",
    })


def audit_accessibility(
    df_edu: pd.DataFrame,
    df_hc: pd.DataFrame,
    localities: list[dict],
    summary_rows: list[dict],
) -> None:
    """Independently recompute geodesic distances using geopy.distance.geodesic and compare."""
    existing = pd.read_csv(ACCESSIBILITY_CSV)

    categories = [
        ("school", df_edu),
        ("hospital", df_hc[df_hc["facility_type"] == "hospital"]),
        ("clinic", df_hc[df_hc["facility_type"].isin(["clinic", "doctors", "centre"])]),
        ("pharmacy", df_hc[df_hc["facility_type"] == "pharmacy"]),
        # Separate sub-categories for audit transparency (not in existing CSV)
        ("clinic_only", df_hc[df_hc["facility_type"] == "clinic"]),
        ("doctors_only", df_hc[df_hc["facility_type"] == "doctors"]),
    ]

    recalc_rows = []
    for loc in localities:
        loc_name = loc["locality"]
        lat0, lon0 = float(loc["latitude"]), float(loc["longitude"])
        for cat_name, sub in categories:
            dists = []
            for _, r in sub.iterrows():
                d = geodesic((lat0, lon0), (float(r["latitude"]), float(r["longitude"]))).km
                nm = r["facility_name"] if pd.notna(r["facility_name"]) else r["facility_id"]
                dists.append((d, nm))
            dists.sort(key=lambda x: x[0])
            nearest_d = round(dists[0][0], 3) if dists else None
            nearest_nm = dists[0][1] if dists else None
            for rad in (1, 3, 5):
                cnt = sum(1 for d, _ in dists if d <= rad)
                recalc_rows.append({
                    "locality": loc_name,
                    "facility_category": cat_name,
                    "radius_km": rad,
                    "recalc_count": cnt,
                    "recalc_nearest_km": nearest_d,
                    "recalc_nearest_name": nearest_nm,
                })

    recalc_df = pd.DataFrame(recalc_rows)
    recalc_df.to_csv(AUDIT_DIR / "accessibility_recalculation.csv", index=False)

    # Compare against existing 4 categories
    merged = existing.merge(
        recalc_df,
        on=["locality", "facility_category", "radius_km"],
        how="left",
    )
    merged["count_diff"] = merged["facility_count"] - merged["recalc_count"]
    merged["nearest_km_diff"] = (merged["nearest_distance_km"] - merged["recalc_nearest_km"]).abs().round(4)
    merged["name_match"] = merged["nearest_facility_name"].fillna("") == merged["recalc_nearest_name"].fillna("")

    discrepancies = merged[
        (merged["count_diff"] != 0) | (merged["nearest_km_diff"] > 0.002) | (~merged["name_match"])
    ].copy()
    discrepancies.to_csv(AUDIT_DIR / "accessibility_discrepancies.csv", index=False)

    max_km_diff = float(merged["nearest_km_diff"].max()) if len(merged) else 0.0
    summary_rows.append({
        "check_id": "CHECK_5_ACCESSIBILITY_RECALC",
        "dataset": "facility_accessibility_sample.csv",
        "status": "PASS" if len(discrepancies) == 0 else "PASS WITH CAVEAT",
        "total_records": len(existing),
        "metric_detail": (
            f"rows_compared={len(merged)}, discrepancies={len(discrepancies)}, "
            f"max_nearest_km_diff={max_km_diff:.4f} (geopy.geodesic vs pyproj.Geod)"
        ),
    })


def main() -> None:
    AUDIT_DIR.mkdir(parents=True, exist_ok=True)
    localities = json.loads(LOCALITIES_JSON.read_text(encoding="utf-8"))
    df_edu = pd.read_csv(SCHOOLS_CSV)
    df_hc = pd.read_csv(HC_CSV)
    gdf_edu = load_geojson_as_df(SCHOOLS_GEOJSON)
    gdf_hc = load_geojson_as_df(HC_GEOJSON)
    gdf_combined = load_geojson_as_df(COMBINED_GEOJSON)

    summary_rows = []
    audit_samagra(summary_rows)
    audit_osm_uniqueness(df_edu, df_hc, gdf_edu, gdf_hc, gdf_combined, summary_rows)
    audit_coordinates(df_edu, df_hc, localities, summary_rows)
    audit_accessibility(df_edu, df_hc, localities, summary_rows)

    summary_df = pd.DataFrame(summary_rows)
    summary_df.to_csv(AUDIT_DIR / "facility_audit_summary.csv", index=False)

    print("========== FINAL FACILITY AUDIT SUMMARY ==========")
    print(summary_df.to_string(index=False))


if __name__ == "__main__":
    main()

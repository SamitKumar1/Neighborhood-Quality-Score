import csv
import json
from pathlib import Path
from geopy.distance import geodesic

STATIONS = [
    ("Dasna Dehat", 28.684514, 77.536291),
    ("Govindpuram", 28.694528, 77.494705),
    ("Indirapuram", 28.646233, 77.358075),
    ("Loni", 28.757294, 77.278792),
    ("New Tehsil-Loni", 28.737621, 77.311662),
    ("Sanjay Nagar", 28.685382, 77.453839),
    ("Vasundhara", 28.6603346, 77.3572563),
    ("Ved Vihar-Loni", 28.739153, 77.273668),
    ("Wave City", 28.646675, 77.489049),
]

BASE_DIR = Path(__file__).resolve().parent / "processed"
VALIDATED_FILE = BASE_DIR / "validated_localities.json"
DIST_CSV = BASE_DIR / "aqi_station_locality_distances.csv"
COV_CSV = BASE_DIR / "aqi_locality_coverage.csv"

with VALIDATED_FILE.open("r", encoding="utf-8") as f:
    localities = json.load(f)

dist_rows = []
cov_rows = []

for loc in localities:
    loc_coord = (loc["latitude"], loc["longitude"])
    per_loc = []
    for station_name, st_lat, st_lon in STATIONS:
        dist_km = round(geodesic(loc_coord, (st_lat, st_lon)).kilometers, 3)
        row = {
            "locality": loc["locality"],
            "locality_latitude": loc["latitude"],
            "locality_longitude": loc["longitude"],
            "station_name": station_name,
            "station_latitude": st_lat,
            "station_longitude": st_lon,
            "distance_km": dist_km,
            "coordinate_source": loc["coordinate_source"],
            "coordinate_confidence": loc["coordinate_confidence"],
        }
        dist_rows.append(row)
        per_loc.append(row)

    per_loc.sort(key=lambda r: r["distance_km"])
    nearest, second = per_loc[0], per_loc[1]
    cov_rows.append({
        "locality": loc["locality"],
        "nearest_station": nearest["station_name"],
        "nearest_distance_km": nearest["distance_km"],
        "second_nearest_station": second["station_name"],
        "second_nearest_distance_km": second["distance_km"],
        "coverage_status": "TODO",
        "reason": "TODO",
        "limitations": "TODO",
    })

with DIST_CSV.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=list(dist_rows[0].keys()))
    writer.writeheader()
    writer.writerows(dist_rows)

with COV_CSV.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=list(cov_rows[0].keys()))
    writer.writeheader()
    writer.writerows(cov_rows)

print(f"Wrote {len(dist_rows)} rows to {DIST_CSV}")
print(f"Wrote {len(cov_rows)} rows to {COV_CSV}")
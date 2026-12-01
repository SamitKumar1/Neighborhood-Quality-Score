import csv
import json
import re
from collections import defaultdict
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
INPUT_FILE = BASE_DIR / "raw" / "aqi_all_records.json"
OUTPUT_FILE = BASE_DIR / "processed" / "aqi_sample.csv"
SOURCE_NAME = "data.gov.in - CPCB"

POLLUTANTS = ["PM2.5", "PM10", "NO2", "SO2", "CO", "OZONE", "NH3"]

with open(INPUT_FILE, "r", encoding="utf-8") as file:
    records = json.load(file)


def make_station_id(station_name):
    """
    Generate a stable internal ID from the station name.
    This is NOT an official CPCB station ID.
    """
    slug = re.sub(
        r"[^a-z0-9]+",
        "_",
        station_name.lower(),
    ).strip("_")
    return slug


def get_average(record):
    """
    Support both field naming conventions.
    """
    raw_value = record.get("avg_value")
    if raw_value is None:
        raw_value = record.get("pollutant_avg")

    if raw_value in (None, "", "NA", "N/A"):
        return None

    try:
        return float(raw_value)
    except (TypeError, ValueError):
        return None


stations = defaultdict(lambda: {"meta": None, "pollutants": {}})

for record in records:
    station_name = record.get("station", "Unknown")
    station_entry = stations[station_name]

    if station_entry["meta"] is None:
        station_entry["meta"] = {
            "station_id": make_station_id(station_name),
            "station": station_name,
            "city": record.get("city"),
            "state": record.get("state"),
            "country": record.get("country"),
            "latitude": record.get("latitude"),
            "longitude": record.get("longitude"),
            "last_update": record.get("last_update"),
            "source": SOURCE_NAME,
        }

    pollutant = record.get("pollutant_id")
    if pollutant:
        avg = get_average(record)
        if avg is not None:
            station_entry["pollutants"][pollutant] = avg

fieldnames = [
    "station_id",
    "station",
    "city",
    "state",
    "country",
    "latitude",
    "longitude",
    "last_update",
    "source",
    *POLLUTANTS,
]

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

with open(OUTPUT_FILE, "w", encoding="utf-8", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=fieldnames)
    writer.writeheader()

    for station_name in sorted(stations):
        entry = stations[station_name]
        row = {**entry["meta"]}
        for pollutant in POLLUTANTS:
            row[pollutant] = entry["pollutants"].get(pollutant, "")
        writer.writerow(row)

print("========== SAMPLE PREPARATION SUMMARY ==========")
print("Input records:", len(records))
print("Unique stations written:", len(stations))
print("Saved to:", OUTPUT_FILE)

import json
from collections import defaultdict
from pathlib import Path

RAW_PATH = Path(__file__).resolve().parents[1] / "raw" / "aqi_all_records.json"

with open(RAW_PATH, "r", encoding="utf-8") as file:
    records = json.load(file)

stations = defaultdict(list)
for record in records:
    station_name = record.get("station", "Unknown")
    stations[station_name].append(record)

print("\n========== DATASET SUMMARY ==========")
print("Total records:", len(records))
print("Unique stations:", len(stations))

# Inspect each station
print("\n========== STATION DETAILS ==========")
for station_name, station_records in sorted(stations.items()):
    pollutants = sorted({
        record.get("pollutant_id", "Unknown")
        for record in station_records
    })
    print(f"\nStation: {station_name}")
    print(
        "Coordinates:",
        station_records[0].get("latitude"),
        station_records[0].get("longitude"),
    )
    print("Pollutants:", ", ".join(pollutants))
    print("Number of records:", len(station_records))

# Check pollutant availability
print("\n========== POLLUTANT COVERAGE ==========")
pollutant_counts = defaultdict(int)
for record in records:
    pollutant_counts[record.get("pollutant_id", "Unknown")] += 1

for pollutant, count in sorted(pollutant_counts.items()):
    print(f"{pollutant}: {count} records")

# Check missing values
print("\n========== MISSING VALUE CHECK ==========")
fields = [
    "station",
    "last_update",
    "latitude",
    "longitude",
    "pollutant_id",
    "min_value",
    "max_value",
    "avg_value",
]

for field in fields:
    missing = sum(
        1 for record in records
        if record.get(field) in (None, "", "NA", "N/A")
    )
    print(f"{field}: {missing} missing values")

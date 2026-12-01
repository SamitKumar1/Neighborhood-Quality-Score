import json
from collections import defaultdict
from datetime import datetime
from pathlib import Path

RAW_PATH = Path(__file__).resolve().parents[1] / "raw" / "aqi_all_records.json"

with open(RAW_PATH, "r", encoding="utf-8") as file:
    records = json.load(file)

TIMESTAMP_FORMATS = ("%d-%m-%Y %H:%M:%S", "%Y-%m-%d %H:%M:%S")


def parse_timestamp(value):
    if not value:
        return None
    for fmt in TIMESTAMP_FORMATS:
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            continue
    return None


valid_timestamps = []
for record in records:
    parsed = parse_timestamp(record.get("last_update"))
    if parsed is not None:
        valid_timestamps.append(parsed)

print("\n========== TIME COVERAGE ==========")
print("Total records:", len(records))
print("Valid timestamps:", len(valid_timestamps))
print("Unparsed timestamps:", len(records) - len(valid_timestamps))
if valid_timestamps:
    print("Earliest reading:", min(valid_timestamps))
    print("Latest reading:", max(valid_timestamps))

# Group records by station and pollutant
groups = defaultdict(list)
for record in records:
    key = (
        record.get("station"),
        record.get("pollutant_id"),
    )
    groups[key].append(record)

print("\n========== STATION-POLLUTANT COVERAGE ==========")
for (station, pollutant), items in sorted(groups.items()):
    unique_times = {
        item.get("last_update") for item in items
    }
    missing_avg = sum(
        1 for item in items
        if item.get("avg_value") in (None, "", "NA", "N/A")
    )
    print(
        f"{station} | {pollutant} | "
        f"Records: {len(items)} | "
        f"Unique timestamps: {len(unique_times)} | "
        f"Missing average: {missing_avg}"
    )

print("\n========== UNIQUE OBSERVATION TIMES ==========")
for station in sorted({
    record.get("station") for record in records
}):
    station_times = sorted({
        record.get("last_update")
        for record in records
        if record.get("station") == station
    })
    print(f"\n{station}")
    for timestamp in station_times:
        print(" ", timestamp)

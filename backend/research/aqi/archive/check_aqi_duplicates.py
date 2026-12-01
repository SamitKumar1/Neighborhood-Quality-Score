import json
from collections import defaultdict
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_FILE = BASE_DIR / "raw" / "aqi_all_records.json"

with open(DATA_FILE, "r", encoding="utf-8") as file:
    records = json.load(file)

groups = defaultdict(list)

for record in records:
    key = (
        record.get("station"),
        record.get("pollutant_id"),
        record.get("last_update"),
    )
    groups[key].append(record)

print("\n========== DUPLICATE VALUE INSPECTION ==========")

for key, group in groups.items():
    if len(group) > 1:
        station, pollutant, timestamp = key
        print("\n-----------------------------------")
        print("Station:", station)
        print("Pollutant:", pollutant)
        print("Timestamp:", timestamp)

        for i, record in enumerate(group, start=1):
            print(f"\nRecord {i}")
            print("Min:", record.get("min_value"))
            print("Max:", record.get("max_value"))
            print("Avg:", record.get("avg_value"))

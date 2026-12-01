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

exact_groups = 0
different_groups = 0

for key, group in groups.items():
    if len(group) > 1:
        first_record = group[0]
        all_identical = all(
            record == first_record
            for record in group[1:]
        )

        if all_identical:
            exact_groups += 1
        else:
            different_groups += 1
            print("\nDifferent records found:", key)
            for record in group:
                print(json.dumps(record, indent=2))

print("\n========== FINAL DUPLICATE VERIFICATION ==========")
print("Exact duplicate groups:", exact_groups)
print("Groups with differences:", different_groups)

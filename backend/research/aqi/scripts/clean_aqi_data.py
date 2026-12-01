import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_FILE = BASE_DIR / "raw" / "aqi_all_records.json"
CLEAN_FILE = BASE_DIR / "processed" / "aqi_cleaned.json"

with open(RAW_FILE, "r", encoding="utf-8") as file:
    records = json.load(file)

# Remove exact duplicate records only.
unique_records = []
seen_records = set()

for record in records:
    # Sort keys so dictionary key order does not matter.
    record_signature = json.dumps(
        record,
        sort_keys=True,
    )

    if record_signature not in seen_records:
        seen_records.add(record_signature)
        unique_records.append(record)

# Create processed directory if it doesn't exist.
CLEAN_FILE.parent.mkdir(parents=True, exist_ok=True)

with open(CLEAN_FILE, "w", encoding="utf-8") as file:
    json.dump(unique_records, file, indent=2)

print("========== CLEANING SUMMARY ==========")
print("Original records:", len(records))
print("Clean records:", len(unique_records))
print("Duplicates removed:", len(records) - len(unique_records))
print("Saved to:", CLEAN_FILE)

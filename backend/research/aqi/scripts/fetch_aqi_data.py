
import os
import json
import requests

from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[3]
load_dotenv(BASE_DIR / ".env")

API_URL = os.getenv("AQI_API_URL")
API_KEY = os.getenv("DATA_GOV_API_KEY")

if not API_URL or not API_KEY:
    raise ValueError("API URL or API key missing from .env")

OUTPUT_DIR = Path(__file__).resolve().parents[1] / "raw"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

PAGE_SIZE = 10
offset = 0
all_records = []
total_records = None

while True:
    params = {
        "api-key": API_KEY,
        "format": "json",
        "offset": offset,
        "limit": PAGE_SIZE,
        "filters[country]": "India",
        "filters[state]": "Uttar Pradesh",
        "filters[city]": "Ghaziabad"
    }

    # data.gov.in's WAF tarpits the default python-requests User-Agent.
    response = requests.get(
        API_URL,
        params=params,
        headers={"User-Agent": "Mozilla/5.0"},
        timeout=30
    )

    response.raise_for_status()
    data = response.json()

    if total_records is None:
        total_records = int(data.get("total", 0))

    records = data.get("records", [])

    print(
        f"Offset: {offset} | "
        f"Retrieved: {len(records)} | "
        f"Total available: {total_records}"
    )

    # Save original response for each page
    page_path = OUTPUT_DIR / f"aqi_page_{offset}.json"

    with open(page_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)

    if not records:
        break

    all_records.extend(records)

    offset += len(records)

    if offset >= total_records:
        break

# Save all retrieved records together
combined_path = OUTPUT_DIR / "aqi_all_records.json"

with open(combined_path, "w", encoding="utf-8") as file:
    json.dump(all_records, file, indent=4, ensure_ascii=False)

print("\n--- Collection Summary ---")
print("Total available:", total_records)
print("Total retrieved:", len(all_records))
print("Saved to:", combined_path)

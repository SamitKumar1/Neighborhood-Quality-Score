
import os
from pathlib import Path

import requests
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[3]
load_dotenv(BASE_DIR / ".env")

API_KEY = os.getenv("DATA_GOV_API_KEY")
API_URL = os.getenv("AQI_API_URL")

base_params = {
    "api-key": API_KEY,
    "format": "json",
    "limit": 1000,
}

tests = [
    ("No filter", {}),
    (
        "Station filter",
        {"filters[station]": "Vasundhara, Ghaziabad - UPPCB"},
    ),
    (
        "Timestamp filter",
        {"filters[last_update]": "01-12-2026 11:00:00"},
    ),
]

for label, filters in tests:
    # data.gov.in's WAF tarpits the default python-requests User-Agent.
    response = requests.get(
        API_URL,
        params={**base_params, **filters},
        headers={"User-Agent": "Mozilla/5.0"},
        timeout=30,
    )

    print(f"\n========== {label} ==========")
    print("HTTP:", response.status_code)

    response.raise_for_status()
    data = response.json()

    print("Total:", data.get("total"))
    print("Count:", data.get("count"))

    records = data.get("records", [])

    if records:
        print("First station:", records[0].get("station"))
        print("First timestamp:", records[0].get("last_update"))

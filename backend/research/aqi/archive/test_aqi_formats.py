import csv
import io
import json
import os
from pathlib import Path
import requests
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[3]
load_dotenv(BASE_DIR / ".env")

API_URL = os.getenv("AQI_API_URL")
API_KEY = os.getenv("DATA_GOV_API_KEY")

if not API_URL or not API_KEY:
    raise ValueError("AQI_API_URL or DATA_GOV_API_KEY missing from .env")

OUTPUT_DIR = Path(__file__).resolve().parents[1] / "processed"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

COMMON_PARAMS = {
    "api-key": API_KEY,
    "offset": 0,
    "limit": 1000,
    "filters[country]": "India",
    "filters[state]": "Uttar Pradesh",
    "filters[city]": "Ghaziabad",
}

HEADERS = {"User-Agent": "Mozilla/5.0"}


def test_format(response_format):
    print(f"\n========== TESTING {response_format.upper()} ==========")
    params = {
        **COMMON_PARAMS,
        "format": response_format,
    }

    response = requests.get(
        API_URL,
        params=params,
        headers=HEADERS,
        timeout=30,
    )

    print("HTTP Status:", response.status_code)
    print("Content-Type:", response.headers.get("Content-Type"))
    print("Response length (bytes):", len(response.content))

    response.raise_for_status()

    output_path = OUTPUT_DIR / f"aqi_format_test.{response_format}"
    output_path.write_bytes(response.content)
    print("Saved to:", output_path)

    if response_format == "json":
        data = response.json()
        records = data.get("records", [])
        print("JSON total:", data.get("total"))
        print("JSON records:", len(records))
    elif response_format == "csv":
        reader = csv.DictReader(io.StringIO(response.text))
        rows = list(reader)
        print("CSV columns:", reader.fieldnames)
        print("CSV rows:", len(rows))
    elif response_format == "xml":
        print("XML preview:", response.text[:200].replace("\n", " "))


if __name__ == "__main__":
    for fmt in ("json", "csv", "xml"):
        try:
            test_format(fmt)
        except Exception as exc:
            print(f"Error testing {fmt}: {exc}")

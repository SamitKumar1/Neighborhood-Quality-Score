import json
import ssl
import time
from pathlib import Path
import certifi
from geopy.geocoders import Nominatim

BASE_DIR = Path(__file__).resolve().parents[1]
OUTPUT_FILE = BASE_DIR / "processed" / "locality_candidates.json"

LOCALITIES = [
    "Vasundhara, Ghaziabad, Uttar Pradesh, India",
    "Vaishali, Ghaziabad, Uttar Pradesh, India",
    "Indirapuram, Ghaziabad, Uttar Pradesh, India",
    "Pratap Vihar, Ghaziabad, Uttar Pradesh, India",
    "Mohan Nagar, Ghaziabad, Uttar Pradesh, India",
]

ssl_context = ssl.create_default_context(cafile=certifi.where())

geolocator = Nominatim(
    user_agent="neighbourhood_quality_score_research",
    ssl_context=ssl_context,
)

results = {}

for locality in LOCALITIES:
    print(f"\nSearching: {locality}")

    locations = geolocator.geocode(
        locality,
        exactly_one=False,
        limit=3,
        addressdetails=True,
        country_codes="in",
    )

    if not locations:
        print("No results found.")
        results[locality] = []
        time.sleep(1)
        continue

    candidates = []

    for index, location in enumerate(locations, start=1):
        candidate = {
            "candidate_number": index,
            "latitude": location.latitude,
            "longitude": location.longitude,
            "display_name": location.address,
            "osm_type": location.raw.get("osm_type"),
            "osm_id": location.raw.get("osm_id"),
            "category": location.raw.get("category"),
            "type": location.raw.get("type"),
            "boundingbox": location.raw.get("boundingbox"),
            "address": location.raw.get("address", {}),
        }
        candidates.append(candidate)

        print(f"\nCandidate {index}")
        print("Name:", candidate["display_name"])
        print(
            "Coordinates:",
            candidate["latitude"],
            candidate["longitude"],
        )

    results[locality] = candidates
    time.sleep(1)

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
    json.dump(results, file, indent=2, ensure_ascii=False)

print("\nSaved locality candidates to:", OUTPUT_FILE)

"""Download OpenStreetMap Education and Healthcare facilities via Overpass API
within a 5 km radius around each of the 5 canonical locality reference points.

Reads locality coordinates from:
    backend/research/aqi/processed/validated_localities.json

Saves raw Overpass JSON responses to:
    backend/research/schools_healthcare/data/raw/osm/education/<locality>_5km.json
    backend/research/schools_healthcare/data/raw/osm/healthcare/<locality>_5km.json

Run from repository root:
    python3 backend/research/schools_healthcare/scripts/fetch_osm_facilities.py
"""

import json
import time
from pathlib import Path
import requests


LOCALITIES_JSON = Path("backend/research/aqi/processed/validated_localities.json")
RAW_EDU_DIR = Path("backend/research/schools_healthcare/data/raw/osm/education")
RAW_HC_DIR = Path("backend/research/schools_healthcare/data/raw/osm/healthcare")

OVERPASS_ENDPOINTS = [
    "https://overpass-api.de/api/interpreter",
    "https://z.overpass-api.de/api/interpreter",
    "https://overpass.osm.ch/api/interpreter",
]
HEADERS = {"User-Agent": "NeighborhoodQualityScore-Research/1.0"}
RADIUS_METERS = 5000


def build_education_query(lat: float, lon: float, radius_m: int) -> str:
    return (
        f"[out:json][timeout:60];\n"
        f"(\n"
        f'  nwr(around:{radius_m},{lat},{lon})["amenity"~"^(school|kindergarten|college|university)$"];\n'
        f");\n"
        f"out center tags;"
    )


def build_healthcare_query(lat: float, lon: float, radius_m: int) -> str:
    return (
        f"[out:json][timeout:60];\n"
        f"(\n"
        f'  nwr(around:{radius_m},{lat},{lon})["amenity"~"^(hospital|clinic|doctors|dentist|pharmacy)$"];\n'
        f'  nwr(around:{radius_m},{lat},{lon})["healthcare"~"^(centre|doctor|hospital|clinic|pharmacy|laboratory)$"];\n'
        f");\n"
        f"out center tags;"
    )


def query_overpass(query: str) -> dict:
    """Query Overpass with retries and endpoint fallback."""
    last_err = None
    for ep in OVERPASS_ENDPOINTS:
        for attempt in range(2):
            try:
                resp = requests.post(ep, data={"data": query}, headers=HEADERS, timeout=75)
                if resp.status_code == 200:
                    data = resp.json()
                    if data.get("elements"):
                        return data
                    last_err = f"{ep} returned 0 elements"
                last_err = f"{ep} HTTP {resp.status_code}: {resp.text[:120]}"
            except Exception as exc:
                last_err = f"{ep} {type(exc).__name__}: {exc}"
            time.sleep(2)
    raise RuntimeError(f"All Overpass endpoints failed. Last error: {last_err}")


def slugify(name: str) -> str:
    return name.strip().lower().replace(" ", "_")


def main() -> None:
    if not LOCALITIES_JSON.exists():
        raise FileNotFoundError(f"Missing canonical localities file: {LOCALITIES_JSON}")

    localities = json.loads(LOCALITIES_JSON.read_text(encoding="utf-8"))
    RAW_EDU_DIR.mkdir(parents=True, exist_ok=True)
    RAW_HC_DIR.mkdir(parents=True, exist_ok=True)

    for loc in localities:
        name = loc["locality"]
        lat = loc["latitude"]
        lon = loc["longitude"]
        slug = slugify(name)

        # 1. Education
        edu_out = RAW_EDU_DIR / f"{slug}_5km.json"
        if edu_out.exists():
            edu_data = json.loads(edu_out.read_text(encoding="utf-8"))
            print(f"[CACHED] Education {name}: {len(edu_data.get('elements', []))} elements")
        else:
            edu_data = query_overpass(build_education_query(lat, lon, RADIUS_METERS))
            edu_out.write_text(json.dumps(edu_data, indent=2), encoding="utf-8")
            print(f"[DOWNLOADED] Education {name}: {len(edu_data.get('elements', []))} elements -> {edu_out}")
            time.sleep(2)

        # 2. Healthcare
        hc_out = RAW_HC_DIR / f"{slug}_5km.json"
        if hc_out.exists():
            hc_data = json.loads(hc_out.read_text(encoding="utf-8"))
            print(f"[CACHED] Healthcare {name}: {len(hc_data.get('elements', []))} elements")
        else:
            hc_data = query_overpass(build_healthcare_query(lat, lon, RADIUS_METERS))
            hc_out.write_text(json.dumps(hc_data, indent=2), encoding="utf-8")
            print(f"[DOWNLOADED] Healthcare {name}: {len(hc_data.get('elements', []))} elements -> {hc_out}")
            time.sleep(2)


if __name__ == "__main__":
    main()

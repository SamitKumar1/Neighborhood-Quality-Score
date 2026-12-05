"""Fetch OSM transit stations, expressway/elevated road corridors, and probe official portals for Task 2.7.

Run from repository root:
    python backend/research/infrastructure/scripts/fetch_infrastructure_sources.py
"""

from __future__ import annotations

import json
import time
from pathlib import Path
import httpx

RAW_OSM = Path("backend/research/infrastructure/data/raw/osm")
RAW_OFFICIAL = Path("backend/research/infrastructure/data/raw/official")

OVERPASS_ENDPOINTS = [
    "https://overpass-api.de/api/interpreter",
    "https://z.overpass-api.de/api/interpreter",
    "https://overpass.osm.ch/api/interpreter",
]
HEADERS = {"User-Agent": "NeighborhoodQualityScore-Research/1.0"}

# Bounding box covering all 5 pilot localities + surrounding Metro/RRTS hubs (Noida Electronic City -> Shaheed Sthal -> Guldhar)
GHAZIABAD_TRANSIT_BBOX = (28.590, 77.290, 28.720, 77.470)  # south, west, north, east

OFFICIAL_URLS = {
    "ncrtc": "https://ncrtc.in",
    "dmrc": "https://www.delhimetrorail.com",
    "gda": "https://gdaghaziabad.com",
    "nhai": "https://nhai.gov.in",
}


def query_overpass(query: str) -> dict:
    last_err = None
    with httpx.Client(headers=HEADERS, timeout=75.0) as client:
        for ep in OVERPASS_ENDPOINTS:
            for _ in range(2):
                try:
                    r = client.post(ep, data={"data": query})
                    if r.status_code == 200:
                        return r.json()
                    last_err = f"{ep} HTTP {r.status_code}: {r.text[:120]}"
                except Exception as exc:
                    last_err = f"{ep} {type(exc).__name__}: {exc}"
                time.sleep(2)
    raise RuntimeError(f"All Overpass endpoints failed: {last_err}")


def main() -> None:
    RAW_OSM.mkdir(parents=True, exist_ok=True)
    RAW_OFFICIAL.mkdir(parents=True, exist_ok=True)
    s, w, n, e = GHAZIABAD_TRANSIT_BBOX

    # 1. Metro & RRTS stations
    stations_q = f"""
    [out:json][timeout:60];
    (
      nwr({s},{w},{n},{e})["railway"~"^(station|halt|subway_entrance)$"];
      nwr({s},{w},{n},{e})["station"~"^(subway|light_rail|rail)$"];
      nwr({s},{w},{n},{e})["public_transport"="station"];
    );
    out center tags;
    """
    st_file = RAW_OSM / "transit_stations_raw.json"
    if not st_file.exists():
        data = query_overpass(stations_q)
        st_file.write_text(json.dumps(data, indent=2), encoding="utf-8")
        print(f"Saved OSM stations: {len(data.get('elements', []))} elements")
    else:
        print("Cached OSM stations found")

    # 2. Major highway / expressway / elevated road geometries
    roads_q = f"""
    [out:json][timeout:60];
    (
      way({s},{w},{n},{e})["highway"~"^(motorway|trunk)$"];
      way({s},{w},{n},{e})["name"~"Delhi.?Meerut|Hindon Elevated|NH.?9|NH.?24",i];
    );
    out body geom;
    """
    rd_file = RAW_OSM / "major_roads_raw.json"
    if not rd_file.exists():
        time.sleep(2)
        data = query_overpass(roads_q)
        rd_file.write_text(json.dumps(data, indent=2), encoding="utf-8")
        print(f"Saved OSM major roads: {len(data.get('elements', []))} elements")
    else:
        print("Cached OSM major roads found")

    # 3. Probe official agency portals
    probe_results = {}
    with httpx.Client(headers=HEADERS, timeout=20.0, follow_redirects=True, verify=False) as client:
        for key, url in OFFICIAL_URLS.items():
            try:
                r = client.get(url)
                probe_results[key] = {
                    "url": str(r.url),
                    "status_code": r.status_code,
                    "content_type": r.headers.get("content-type"),
                    "bytes": len(r.text),
                }
            except Exception as exc:
                probe_results[key] = {"url": url, "error": f"{type(exc).__name__}: {exc}"}
    (RAW_OFFICIAL / "agency_portal_probes.json").write_text(
        json.dumps(probe_results, indent=2), encoding="utf-8"
    )
    print("Saved official portal probes -> agency_portal_probes.json")


if __name__ == "__main__":
    main()
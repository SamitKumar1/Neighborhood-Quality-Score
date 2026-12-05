"""Discover and archive raw green-cover sources for Task 2.5.

Run from repository root:
    python backend/research/green_cover/scripts/fetch_green_cover_sources.py
"""

from __future__ import annotations

import json
import time
from pathlib import Path
import httpx

LOCALITIES_JSON = Path("backend/research/aqi/processed/validated_localities.json")
RAW_OSM_DIR = Path("backend/research/green_cover/data/raw/osm")
RAW_STAC_DIR = Path("backend/research/green_cover/data/raw/stac")

OVERPASS_ENDPOINTS = [
    "https://overpass-api.de/api/interpreter",
    "https://z.overpass-api.de/api/interpreter",
    "https://overpass.osm.ch/api/interpreter",
]
PC_STAC_SEARCH = "https://planetarycomputer.microsoft.com/api/stac/v1/search"
CDSE_STAC_SEARCH = "https://catalogue.dataspace.copernicus.eu/stac/search"
HEADERS = {"User-Agent": "NeighborhoodQualityScore-Research/1.0"}

PILOT_BBOX = [77.305, 28.610, 77.440, 28.705]
GREEN_RADIUS_M = 3000


def slugify(name: str) -> str:
    return name.strip().lower().replace(" ", "_")


def query_overpass(query: str) -> dict:
    last_err = None
    with httpx.Client(headers=HEADERS, timeout=75.0) as client:
        for endpoint in OVERPASS_ENDPOINTS:
            for _ in range(2):
                try:
                    resp = client.post(endpoint, data={"data": query})
                    if resp.status_code == 200:
                        return resp.json()
                    last_err = f"{endpoint} HTTP {resp.status_code}: {resp.text[:150]}"
                except Exception as exc:
                    last_err = f"{endpoint} {type(exc).__name__}: {exc}"
                time.sleep(2)
    raise RuntimeError(f"All Overpass endpoints failed: {last_err}")


def build_green_query(lat: float, lon: float, radius_m: int) -> str:
    return (
        f"[out:json][timeout:60];\n"
        f"(\n"
        f'  nwr(around:{radius_m},{lat},{lon})["leisure"~"^(park|garden|nature_reserve|recreation_ground)$"];\n'
        f'  nwr(around:{radius_m},{lat},{lon})["landuse"~"^(forest|grass|meadow|recreation_ground|village_green|orchard)$"];\n'
        f'  nwr(around:{radius_m},{lat},{lon})["natural"~"^(wood|grassland|scrub|heath)$"];\n'
        f");\n"
        f"out body geom;"
    )


def build_boundary_audit_query(bbox: list[float]) -> str:
    south, west, north, east = bbox[1], bbox[0], bbox[3], bbox[2]
    names = "Vasundhara|Vaishali|Indirapuram|Pratap Vihar|Mohan Nagar"
    return (
        f"[out:json][timeout:60];\n"
        f"(\n"
        f'  nwr({south},{west},{north},{east})["name"~"^({names})$",i]["boundary"];\n'
        f'  nwr({south},{west},{north},{east})["name"~"^({names})$",i]["place"];\n'
        f'  way({south},{west},{north},{east})["name"~"^({names})$",i]["landuse"="residential"];\n'
        f");\n"
        f"out tags bb center;"
    )


def search_stac_paginated(url: str, payload: dict, max_pages: int = 10) -> list[dict]:
    features: list[dict] = []
    next_body = dict(payload)
    with httpx.Client(headers=HEADERS, timeout=45.0) as client:
        for _ in range(max_pages):
            resp = client.post(url, json=next_body)
            resp.raise_for_status()
            data = resp.json()
            batch = data.get("features", [])
            features.extend(batch)
            links = {lnk.get("rel"): lnk for lnk in data.get("links", [])}
            if "next" not in links or not batch:
                break
            next_link = links["next"]
            if next_link.get("method", "GET").upper() == "POST" and "body" in next_link:
                next_body = next_link["body"]
            else:
                break
    return features


def main() -> None:
    localities = json.loads(LOCALITIES_JSON.read_text(encoding="utf-8"))
    RAW_OSM_DIR.mkdir(parents=True, exist_ok=True)
    RAW_STAC_DIR.mkdir(parents=True, exist_ok=True)

    # 1. OSM boundary audit + green spaces
    bfile = RAW_OSM_DIR / "osm_locality_boundaries_audit.json"
    if not bfile.exists():
        bfile.write_text(
            json.dumps(query_overpass(build_boundary_audit_query(PILOT_BBOX)), indent=2),
            encoding="utf-8",
        )
        print("Saved OSM boundary audit")

    for loc in localities:
        out = RAW_OSM_DIR / f"green_{slugify(loc['locality'])}_3km.json"
        if not out.exists():
            data = query_overpass(build_green_query(loc["latitude"], loc["longitude"], GREEN_RADIUS_M))
            out.write_text(json.dumps(data, indent=2), encoding="utf-8")
            print(f"Saved OSM green features for {loc['locality']}: {len(data.get('elements', []))}")
            time.sleep(2)

    # 2. Satellite & Land-Cover STAC inventories
    searches = [
        (
            "sentinel2_l2a_catalog.json",
            {
                "collections": ["sentinel-2-l2a"],
                "bbox": PILOT_BBOX,
                "datetime": "2017-01-01T00:00:00Z/2026-12-05T23:59:59Z",
                "query": {"eo:cloud_cover": {"lt": 15}},
                "limit": 100,
                "sortby": [{"field": "datetime", "direction": "asc"}],
            },
        ),
        (
            "landsat_c2_l2_catalog.json",
            {
                "collections": ["landsat-c2-l2"],
                "bbox": PILOT_BBOX,
                "datetime": "2013-01-01T00:00:00Z/2026-12-05T23:59:59Z",
                "query": {"eo:cloud_cover": {"lt": 15}},
                "limit": 100,
                "sortby": [{"field": "datetime", "direction": "asc"}],
            },
        ),
        (
            "esa_worldcover_catalog.json",
            {"collections": ["esa-worldcover"], "bbox": PILOT_BBOX, "limit": 20},
        ),
    ]
    for fname, body in searches:
        fpath = RAW_STAC_DIR / fname
        if not fpath.exists():
            feats = search_stac_paginated(PC_STAC_SEARCH, body)
            fpath.write_text(json.dumps(feats, indent=2), encoding="utf-8")
            print(f"Saved {fname}: {len(feats)} items")

    # 3. Secondary endpoint availability probe (Copernicus CDSE + Bhuvan)
    probe_path = RAW_STAC_DIR / "external_endpoints_probe.json"
    if not probe_path.exists():
        probes = {}
        with httpx.Client(headers=HEADERS, timeout=20.0, follow_redirects=True) as client:
            for name, method, url, body in [
                ("copernicus_cdse_stac", "POST", CDSE_STAC_SEARCH, {"collections": ["sentinel-2-l2a"], "bbox": PILOT_BBOX, "limit": 3}),
                ("bhuvan_lulc_portal", "GET", "https://bhuvan-app1.nrsc.gov.in/thematic/thematic/index.php", None),
            ]:
                try:
                    r = client.post(url, json=body) if method == "POST" else client.get(url)
                    probes[name] = {"url": url, "status": r.status_code, "len": len(r.text)}
                except Exception as exc:
                    probes[name] = {"url": url, "error": f"{type(exc).__name__}: {exc}"}
        probe_path.write_text(json.dumps(probes, indent=2), encoding="utf-8")
        print("Saved external endpoint probes")


if __name__ == "__main__":
    main()
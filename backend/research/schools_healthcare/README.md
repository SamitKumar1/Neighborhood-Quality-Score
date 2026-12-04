# Schools & Healthcare Accessibility Research (`backend/research/schools_healthcare/`)

## 1. Objective
Geospatial discovery, normalization, official-source verification, data-quality auditing, and preliminary straight-line geodesic proximity analysis for **education** and **healthcare** facilities across the five Ghaziabad V1 pilot localities (**Vasundhara**, **Vaishali**, **Indirapuram**, **Pratap Vihar**, **Mohan Nagar**).

## 2. Folder Structure
```text
backend/research/schools_healthcare/
├── README.md
├── data/
│   ├── raw/
│   │   ├── osm/{education,healthcare}/   # Raw Overpass JSONs (5 km buffers)
│   │   ├── up_education/                 # Samagra Shiksha UP Ghaziabad JSON (752 rows)
│   │   ├── up_health/                    # Ghaziabad NIC hospitals HTML & Ayushman PDF
│   │   └── other_sources/                # MoHFW Health Dynamics 2024-25 PDF
│   ├── interim/extracted/                # Cross-source name-similarity candidates
│   └── processed/
│       ├── schools.csv & schools.geojson
│       ├── healthcare_facilities.csv & healthcare_facilities.geojson
│       ├── facilities_combined.geojson
│       ├── facility_accessibility_sample.csv
│       ├── data_quality_report.csv
│       └── audit/                        # Machine-readable Task 2.4 audit CSVs
├── scripts/
│   ├── fetch_osm_facilities.py
│   ├── process_facilities.py
│   └── run_final_facility_audit.py
└── docs/
    ├── final_data_audit.md
    ├── v1_decisions.md
    ├── facility_source_report.md
    ├── school_data_report.md
    ├── healthcare_data_report.md
    ├── geospatial_methodology.md
    └── data_quality_report.md
```

## 3. Execution Instructions
Run from the repository root (`Neighborhood-Quality-Score/`):
```bash
# 1. Fetch/use cached Overpass JSONs around canonical locality reference points
python3 backend/research/schools_healthcare/scripts/fetch_osm_facilities.py

# 2. Normalize CSVs/GeoJSONs (EPSG:4326) & compute geodesic proximity metrics
python3 backend/research/schools_healthcare/scripts/process_facilities.py

# 3. Run reproducible Task 2.4 audit & independent geodesic recalculation
backend/venv/bin/python backend/research/schools_healthcare/scripts/run_final_facility_audit.py
```

## 4. Audit Results & Known Limitations
- **OSM Integrity (`PASS`):** `186` unique education facilities and `274` unique healthcare facilities (`460` combined, `EPSG:4326`), `0` duplicate `(osm_type, osm_id)` objects, `0` invalid coordinates.
- **Samagra Shiksha UP (`PASS WITH CAVEAT`):** `752` non-geocoded district-wide records (`5` blocks); `748` valid 11-digit UDISE codes (`4` null/invalid), `527` unique UDISE values (`222` UDISE codes duplicated across `448` rows between Bhojpur and Nagar Ghaziabad).
- **Cross-Source Matching (`PASS WITH CAVEAT`):** `2` substring candidates in `school_cross_source_candidates.csv` are both false positives; `0` matches verified or merged.
- **Accessibility Recalculation (`PASS WITH CAVEAT`):** Independent `geopy.distance.geodesic` recalculation matched `60 / 60` rows on counts and nearest distances (`max_diff = 0.0000 km`); `3` rows at Indirapuram hospital flagged `NaN` vs `osm_node_3813078061` name fallback.
- **Mohan Nagar Proxy (`LOW` confidence):** Uses metro-station proxy `node:6397652318` (`28.6785372, 77.3840026`).
- **Attribute Sparsity:** `82.3%` of OSM schools lack `operator:type`, `93.5%` lack education level, and `99.3%` of OSM healthcare facilities lack `beds`/`healthcare:capacity`.

## 5. Licensing & V1 Decisions
- **OSM Attribution:** `© OpenStreetMap contributors` (`https://www.openstreetmap.org/copyright`), **ODbL**.
- **Official Sources:** Samagra Shiksha UP, MoHFW, and Ghaziabad District portals carry separate government terms and are not merged with OSM.
- See [v1_decisions.md](docs/v1_decisions.md) and [final_data_audit.md](docs/final_data_audit.md) for the full 12 V1 decisions and audit evidence.

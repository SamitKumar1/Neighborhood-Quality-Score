# Geospatial Methodology — Schools & Healthcare Accessibility

## 1. Locality Reference Points, Provenance & Confidence

All spatial searches and proximity calculations use the 5 canonical locality reference points in [validated_localities.json](../../aqi/processed/validated_localities.json). Official municipal ward/locality polygon boundaries are unavailable in V1.

| Locality | Latitude | Longitude | Coordinate Source | Confidence | Notes |
|---|---|---|---|---|---|
| **Vasundhara** | `28.6628814` | `77.3757245` | OSM Nominatim `way:513482517` (`residential`) | **High** | Residential way centroid with bounding box |
| **Vaishali** | `28.6471629` | `77.3346949` | OSM Nominatim `node:10811714127` (`suburb`) | **Medium** | Point-only suburb node (rejected metro station POI) |
| **Indirapuram** | `28.6380466` | `77.3644168` | OSM Nominatim `way:113685210` (`neighbourhood`, Windsor Park) | **Medium** | Central neighbourhood proxy; no top-level OSM suburb node |
| **Pratap Vihar** | `28.6444638` | `77.4097432` | OSM Nominatim `node:4009531294` (`locality`) | **Medium** | Point-only locality node |
| **Mohan Nagar** | `28.6785372` | `77.3840026` | OSM Nominatim `node:6397652318` (`station`, GT Road) | **LOW** | **Provisional metro-station proxy** (tagged under Rajendra Nagar); all Mohan Nagar proximity metrics inherit this uncertainty |

## 2. Coordinate Reference System (CRS) & Geometry Handling
- **CRS:** `EPSG:4326` (WGS84) across all CSVs and GeoJSONs (`schools.geojson`, `healthcare_facilities.geojson`, `facilities_combined.geojson`).
- **OSM Ways & Relations:** Queried via Overpass `out center tags;` so campus/building polygons provide geometric centroid coordinates alongside `node` points (a centroid is not necessarily the street entrance).
- **Validation:** Every record is verified for finite lat/lon within `[-90, 90]` / `[-180, 180]` and within the Ghaziabad/NCR bounding box (`28.45–28.90°N`, `77.15–77.65°E`).

## 3. Geodesic Distance & Proximity Bands
- **Distance formula:** Straight-line ellipsoidal geodesic distance on **WGS84**, computed via `pyproj.Geod(ellps="WGS84").inv()` in `process_facilities.py` and independently verified with `geopy.distance.geodesic` (`max_diff = 0.0000 km`). Raw Euclidean lat/lon differences are never used.
- **Proximity bands:** Inclusive (`<=`) `1 km`, `3 km`, and `5 km` buffers around each locality reference point.
- **Category separation:** `school` (all 186 OSM education objects), `hospital`, `clinic` (`clinic + doctors + centre` in `facility_accessibility_sample.csv`, with `clinic_only` and `doctors_only` also audited separately in `accessibility_recalculation.csv`), and `pharmacy` remain separate.

## 4. Limitations & Spatial Interpretation
- **Straight-line geodesic proximity only:** Metrics represent **straight-line geodesic proximity from a representative locality reference point**. They do **not** represent road-network accessibility, travel time, walking/driving distance, or official locality-boundary coverage (e.g., barriers like NH-9, Hindon River, and railway lines are not modeled).
- **Cross-buffer deduplication:** Overpass 5 km buffers overlap across localities; facilities are deduplicated by `(osm_type, osm_id)` before distance computation (`172` education and `294` healthcare overlaps removed).

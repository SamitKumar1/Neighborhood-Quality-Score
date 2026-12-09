# Phase 3, Task 3.3 — Source & Dataset Audit Record

**Date:** 2026-12-08  
**Lead:** Developer 2 (Data & Source Architecture)  
**Technical Review:** Developer 1  
**Status:** Complete

---

## 1. Files & Schemas Inspected

Inspected all Phase 1/2/3 architecture docs (`docs/phase3_*.md`, `docs/decisions.md`, `docs/data-quality-and-source-evaluation.md`, `docs/locality-data-coverage.md`), Task 3.2 database schema (`database/schema.sql`, `backend/app/models/*.py`, `backend/alembic/versions/*.py`), and the actual processed datasets under `backend/research/`:

| Domain | Inspected File Path | Format | Verified Rows | Primary / Natural Key | Geo & Temporal Resolution |
|---|---|---|---:|---|---|
| **Localities** | `backend/research/aqi/processed/validated_localities.json` | JSON | 5 | `locality` | Point proxy (`EPSG:4326`), static V1 (`2026-12-06`) |
| **AQI (24H Hist.)** | `backend/research/aqi/processed/historical_24h_consolidated.csv` | CSV | 9,722 | `(station_id, date)` | 9 monitoring stations, daily 24H (`2021-01-01`–`2026-11-30`) |
| **AQI (1H Hist.)** | `backend/research/aqi/raw/historical/1H/2022/vasundhara.csv` | CSV | 8,760 | `(station, Timestamp)` | 1 station (`Vasundhara`), hourly (`2022`) |
| **AQI (Realtime)** | `backend/research/aqi/processed/aqi_cleaned.json` | JSON | 54 | `(station, last_update, pollutant_id)` | 9 stations, hourly live snapshot (`2026-12-01`) |
| **AQI (Mapping)** | `backend/research/aqi/processed/aqi_station_locality_distances.csv` | CSV | 45 | `(locality, station_name)` | Locality ↔ Station geodesic (`EPSG:4326`) |
| **Education** | `backend/research/schools_healthcare/data/processed/schools.csv` | CSV | 186 | `facility_id` (`source_id`) | Point (`EPSG:4326`), snapshot (`2026-12-03`) |
| **Healthcare** | `backend/research/schools_healthcare/data/processed/healthcare_facilities.csv` | CSV | 274 | `facility_id` (`source_id`) | Point (`EPSG:4326`), snapshot (`2026-12-03`) |
| **Accessibility** | `backend/research/schools_healthcare/data/processed/facility_accessibility_sample.csv` | CSV | 60 | `(locality, facility_category, radius_km)` | Geodesic point-buffer (`1/3/5 km`) |
| **Green Cover (NDVI)** | `backend/research/green_cover/data/processed/green_cover_ndvi_sample.csv` | CSV | 15 | `(locality, season_tag, scene_id)` | `1.5 km` buffer (`EPSG:32643`), 3 seasonal scenes |
| **Green Cover (Summary)** | `backend/research/green_cover/data/processed/green_cover_locality_summary.csv` | CSV | 5 | `locality` | `1.5 km` buffer (`2026-11-29` + WorldCover + OSM) |
| **Green Spaces (OSM)** | `backend/research/green_cover/data/raw/osm/green_*_3km.json` | JSON | 269+ | `(type, id)` | Point/way (`EPSG:4326`), snapshot (`2026-12-05`) |
| **Transit Stations** | `backend/research/infrastructure/data/processed/transit_stations.csv` | CSV | 38 | `osm_id` | Point (`EPSG:4326`), snapshot (`2026-12-06`) |
| **Road Corridors** | `backend/research/infrastructure/data/processed/road_corridors.geojson` | GeoJSON | 575 | `osm_id` | `LineString` (`EPSG:4326`), snapshot (`2026-12-06`) |
| **Infra Projects** | `backend/research/infrastructure/data/raw/official/projects_register.csv` | CSV | 9 | `project_id` | Corridor lifecycle (`INFRA-01`–`09`) |
| **Project Impact** | `backend/research/infrastructure/data/processed/project_locality_impact_sample.csv` | CSV | 45 | `(project_id, locality)` | Geodesic proxy distance |
| **Crime** | `backend/research/crime/data/processed/ghaziabad_crime_by_year.csv` | CSV | 1,255 | `(year, source, area_type, area_name, crime_head)` | District (`1,111`) & Metro City (`144`), annual (`2010–2022`) |
| **Property Prices** | `backend/research/real_estate_prices/data/processed/locality_price_extended.csv` | CSV | 167 | `(locality, quarter, property_type, source)` | Locality (`5`), quarterly (`2022-Q1`–`2026-Q4` partial) |
| **Market Benchmarks** | `backend/research/real_estate_prices/data/processed/market_benchmark_series.csv` | CSV | 118 | `(index_name, geography, index_type, quarter)` | City (`Ghaziabad` NHB 57 + `Delhi` RBI 61), quarterly |

---

## 2. Discrepancies, Missing Datasets & Unresolved Questions

1. **Circle Rates (`circle_rate_series.csv`):** Header-only (`0` rows) because the 3 Ghaziabad SRO PDFs are scanned Hindi documents with noisy OCR. Marked `deferred` in the source registry; no canonical ingestion mapping created for `0`-row V1 data.
2. **Water & Power:** `0` usable datasets (`unavailable` for V1).
3. **Samagra Shiksha UP (`752` non-geocoded rows) & Ghaziabad Police Stations (`25` rows, no polygons):** Retained as non-geocoded/non-scored reference inventories; never merged with OSM facilities or locality crime scores.
4. **Property Prices (`locality_price_sample.csv` vs `locality_price_extended.csv`):** `locality_price_sample.csv` omits `property_type` (`Flat/Apartment` vs `Builder Floor`). `locality_price_extended.csv` is selected as the authoritative source for contracts and ingestion.
5. **AQI Distance Discrepancy (`1.58 km` vs `1.827 km`):** `aqi_station_locality_distances.csv` (`1.827 km` Vasundhara, `1.099 km` Indirapuram, `3.302 km` Mohan Nagar) is authoritative because it uses canonical `validated_localities.json`.
6. **99acres Publication Gate:** Redistribution rights remain `Not verified` (`gated_pending_licensing`); enforced in PostgreSQL via `public_property_price_observations` view.
7. **Format choice for contracts:** `pyyaml` is not installed in `backend/venv`, so machine-readable contracts and mappings are authored in standard **JSON** (`.json`) under `data_contracts/` for zero-dependency validation with Python `json` + `pydantic`.

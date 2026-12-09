# Phase 3, Task 3.4 — Pre-Implementation Audit

**Date:** 2026-12-09  
**Lead:** Developer 1  
**Data Verification:** Developer 2  
**Status:** Complete

---

## 1. Existing Ingestion & Database State

- **Existing ingestion code:** None (`backend/app/ingestion/` does not exist yet).
- **Database schema (Task 3.2):** PostgreSQL 16 + PostGIS 3.4 (`neighborhood-quality-score-db-1`), 20 tables created via Alembic revisions `c027bfa21d6e` and `b4ff263e0a3e` (`localities` seeded with 5 canonical rows; `public_property_price_observations` view active).
- **Contracts & Registry (Task 3.3):** `data_contracts/source_registry.csv` (`18` datasets), `13` canonical JSON contracts, and `13` source mapping JSON files, all verified by `backend/tests/test_data_contracts.py`.

---

## 2. Authoritative Phase 2 Dataset-to-Table Mapping

| # | Domain / Pipeline | Authoritative Input Path | Format | Verified Input Rows | Destination Table | Contract ID |
|---|---|---|---|---:|---|---|
| 1 | `locality` | `backend/research/aqi/processed/validated_localities.json` | JSON | 5 | `localities` | `localities_canonical_v1` |
| 2 | `aqi` | `backend/research/aqi/processed/historical_24h_consolidated.csv` (+ station coords) | CSV | 9,722 station-days (9 stations) | `aqi_stations`, `aqi_observations` | `aqi_stations_canonical_v1`, `aqi_canonical_v1` |
| 3 | `education` | `backend/research/schools_healthcare/data/processed/schools.csv` | CSV | 186 | `education_facilities` | `education_canonical_v1` |
| 4 | `healthcare` | `backend/research/schools_healthcare/data/processed/healthcare_facilities.csv` | CSV | 274 | `healthcare_facilities` | `healthcare_canonical_v1` |
| 5 | `green_cover` | `backend/research/green_cover/data/processed/green_cover_ndvi_sample.csv` | CSV | 15 | `green_cover_observations` | `green_cover_canonical_v1` |
| 6 | `green_spaces` | `backend/research/green_cover/data/raw/osm/green_*_3km.json` | JSON (Overpass) | 5 files (deduplicated by `type/id`) | `green_spaces` | `green_spaces_canonical_v1` |
| 7 | `transit` | `backend/research/infrastructure/data/processed/transit_stations.csv` & `road_corridors.geojson` | CSV + GeoJSON | 38 + 575 | `transit_infrastructure` | `transit_canonical_v1` |
| 8 | `crime` | `backend/research/crime/data/processed/ghaziabad_crime_by_year.csv` | CSV | 1,255 | `crime_observations` | `crime_canonical_v1` |
| 9 | `property_prices` | `backend/research/real_estate_prices/data/processed/locality_price_extended.csv` | CSV | 167 | `property_price_observations` | `property_prices_canonical_v1` |
| 10 | `market_benchmarks` | `backend/research/real_estate_prices/data/processed/market_benchmark_series.csv` | CSV | 118 | `market_benchmarks` | `market_hpi_canonical_v1` |

**Note on `green_spaces`:** The 5 Overpass JSON files (`green_*_3km.json`) contain overlapping 3 km queries around the 5 localities; the ingestion pipeline will deduplicate by `(type, id)` and report exact raw vs. deduplicated counts in reconciliation.  
**Note on `aqi`:** `historical_24h_consolidated.csv` has 9,722 station-days × 7 pollutant columns (`PM2.5`, `PM10`, `NO2`, `SO2`, `NH3`, `CO`, `Ozone`), unpivoted to `68,054` normalized `aqi_observations` rows (preserving `NULL`s and excluding `24H` `CO`/`Ozone` from 8H AQI).

---

## 3. Identified Risks & Safeguards

1. **Foreign-key dependency order:** `data_sources` & `source_datasets` must be seeded before any indicator pipeline runs; `localities` before `green_cover_observations` and `property_price_observations`; `aqi_stations` before `aqi_observations`.
2. **99acres publication gate:** `property_prices` pipeline must force `publication_eligibility = 'gated_pending_licensing'` on all `99acres` rows.
3. **NaN / Blank handling:** Pandas reads empty CSV cells as `NaN`; normalizers must convert all `NaN`/`NA`/blank strings to Python `None` (SQL `NULL`), never `0`.
4. **No Phase 2 file modification:** All readers open Phase 2 files read-only.

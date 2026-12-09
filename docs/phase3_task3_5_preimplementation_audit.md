# Phase 3, Task 3.5 — Pre-Implementation Geospatial Audit

**Date:** 2026-12-09  
**Ownership:** Developer 1 & Developer 2 (Joint Responsibility)  
**Status:** Complete

---

## 1. Spatial Tables, Geometry Types, SRIDs & GiST Indexes

Verified directly against PostgreSQL 16 + PostGIS 3.4 (`neighborhood-quality-score-db-1`):

| Table | Spatial Column | Geometry Type & SRID | GiST Index | Populated Rows |
|---|---|---|---|---:|
| `localities` | `reference_point_geom`, `boundary_geom` | `Point,4326`, `MultiPolygon,4326` (NULL in V1) | `idx_localities_reference_point_geom`, `idx_localities_boundary_geom` | 5 |
| `aqi_stations` | `geom` | `Point,4326` | `idx_aqi_stations_geom` | 9 |
| `education_facilities` | `geom` | `Point,4326` | `idx_education_facilities_geom` | 186 |
| `healthcare_facilities` | `geom` | `Point,4326` | `idx_healthcare_facilities_geom` | 274 |
| `green_cover_observations` | `analysis_buffer_geom` | `Polygon,4326` (nullable) | `idx_green_cover_observations_analysis_buffer_geom` | 15 |
| `green_spaces` | `geom` | `Geometry,4326` (Point/Polygon) | `idx_green_spaces_geom` | 565 |
| `transit_infrastructure` | `geom` | `Geometry,4326` (Point/LineString) | `idx_transit_infrastructure_geom` | 613 |
| `locality_accessibility` | *(Derived table)* | Typed FKs + `distance_km` (`wgs84_geodesic`) | B-tree indexes on all typed FKs | 0 (target of Task 3.5) |

---

## 2. Canonical Locality Registry & Phase 2 Approved Methodology

- **Canonical Localities:** `Vasundhara` (`High`), `Vaishali` (`Medium`), `Indirapuram` (`Medium`), `Pratap Vihar` (`Medium`), `Mohan Nagar` (`Low` — OSM `node:6397652318` metro-station proxy). Boundary geometries remain `NULL` (`unavailable`).
- **Distance & Buffer Methodology:**
  - **Facilities & Transit & AQI:** WGS84 ellipsoidal straight-line geodesic distance (`ST_Distance(::geography)` / `ST_DWithin(::geography)` in PostGIS, matching Phase 2 `geopy.distance.geodesic`), `1 / 3 / 5 km` inclusive (`<=`) buffers. Never labeled as road travel time.
  - **Education & Healthcare Categories:** `education_facilities` (`school`, `college`, `kindergarten`, `university` kept distinct); `healthcare_facilities` (`hospital`, `clinic`, `pharmacy`, `doctors`, `centre`, `dentist`, `diagnostic_laboratory` kept distinct; note Phase 2 `facility_accessibility_sample.csv` grouped `clinic + doctors + centre` as `clinic` in its summary row while keeping `hospital` and `pharmacy` separate).
  - **Green Cover:** Sentinel-2 `10 m` NDVI (`1.5 km` `EPSG:32643` circular buffer) kept strictly separate from OSM `green_spaces` (`1.5 km` / `3 km` buffers, preserving Point & Polygon geometries).
  - **Transit:** Operational `INFRA-01`–`INFRA-07` (`transit_infrastructure`: `38` stations + `575` road corridors) separated from `infrastructure_projects` (`INFRA-08`/`09` `proposed`).
  - **AQI:** Station-to-locality association (`aqi_station_locality_distances.csv`, `Vasundhara = 1.827 km`, `Pratap Vihar = 5.055 km` weak coverage) kept separate from `aqi_observations`.

---

## 3. Implementation Plan

1. Create `backend/app/geospatial/` with shared PostGIS query/distance/validation utilities (`core/`), domain processors (`facilities.py`, `green_cover.py`, `transit.py`, `aqi.py`), reproducible `cli.py`, and validation reporting.
2. Persist derived locality-to-asset distances idempotently into `locality_accessibility` (atomic per-`(locality_id, target_entity_type)` refresh within a transaction, requiring zero schema changes).
3. Independently reproduce Phase 2 facility, AQI, green-cover, and transit benchmarks and document the Vasundhara `1.58 km` vs `1.827 km` discrepancy in `phase3_task3_5_validation_report.md`.

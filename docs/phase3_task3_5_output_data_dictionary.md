# Phase 3, Task 3.5 — Geospatial Output Data Dictionary

## 1. `locality_accessibility` (PostgreSQL Derived Table — 4,619 Rows)

| Column | Type | Description |
|---|---|---|
| `locality_id` | `UUID` | FK to `localities.id` |
| `target_entity_type` | `VARCHAR(48)` | `aqi_station`, `education_facility`, `healthcare_facility`, `green_space`, or `transit_infrastructure` |
| `aqi_station_id` / `education_facility_id` / `healthcare_facility_id` / `green_space_id` / `transit_infrastructure_id` | `UUID` (nullable) | Exactly one typed FK populated per row (`ck_loc_access_single_typed_target`) |
| `distance_km` | `NUMERIC(10,4)` | WGS84 geodesic straight-line distance in km (`>= 0`) |
| `distance_unit` | `VARCHAR(16)` | `km` |
| `distance_method` | `VARCHAR(64)` | `wgs84_geodesic` |
| `processing_version` | `VARCHAR(48)` | `3.5.0` |
| `source_dataset_id` | `UUID` | FK to `source_datasets.id` |
| `validation_status` | `VARCHAR(32)` | `verified` |

## 2. CLI JSON Report Outputs (`backend/logs/geospatial/`)

Each domain module returns structured JSON per canonical locality including `coordinate_confidence`, counts (`1/3/5 km`), nearest asset distance & name, category distributions, and mandatory disclosures (`ODbL` attribution, `Poor coverage` for Pratap Vihar, `proposed_infrastructure_excluded`).

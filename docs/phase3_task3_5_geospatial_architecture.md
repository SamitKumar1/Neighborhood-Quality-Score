# Phase 3, Task 3.5 — Geospatial Processing Architecture

**Date:** 2026-12-09  
**Ownership:** Developer 1 & Developer 2 (Joint)

## 1. Package Layout (`backend/app/geospatial/`)

- `core/queries.py`: Shared PostGIS `ST_Distance(::geography)` geodesic queries, `ST_IsValid`/`ST_SRID` validation, Mohan Nagar confidence check, and atomic idempotent `replace_locality_accessibility()` writer.
- `facilities.py`: Education (`school` vs `college`/`kindergarten`/`university`) and Healthcare (`hospital`, `clinic`, `pharmacy`, `doctors`, `centre`, `dentist`, `diagnostic_laboratory`) `1/3/5 km` accessibility counts and nearest distances.
- `green_cover.py`: Sentinel-2 `10 m` NDVI observations kept strictly separate from OSM `green_spaces` (`1.5 km` buffer counts, nearest distance, Point/Polygon geometry preserved).
- `transit.py`: Operational `transit_infrastructure` (`INFRA-01`–`07` Metro, RRTS, Expressways, Elevated Roads) proximity; proposed `INFRA-08`/`09` excluded.
- `aqi.py`: Locality-to-station geodesic association (`nearest_station`, `second_nearest_station`, coverage tier) keeping stations, observations, and localities separate.
- `cli.py`: Reproducible CLI (`validate`, `facilities`, `green-cover`, `transit`, `aqi`, `all`) writing JSON reports to `backend/logs/geospatial/`.

## 2. Persistence & Idempotency

Derived locality-to-asset distances are persisted in `locality_accessibility` (`4,619` rows across `education_facility`, `healthcare_facility`, `green_space`, `transit_infrastructure`, and `aqi_station` using typed nullable FKs). Each run atomically replaces rows by `target_entity_type` inside a single SQLAlchemy transaction, ensuring repeat runs produce zero duplicates.

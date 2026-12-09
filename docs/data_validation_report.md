# Phase 3 Consolidated Data Validation Report

**Date:** 2026-12-09  
**Test Suite Result:** `41 passed, 4 warnings in 2.65s` (`backend/logs/pytest_phase3_results.xml`)

## 1. Source-to-Database Reconciliation Summary

| Domain | Input Count | Collapsed Dups | Final DB Count | Unexplained Loss |
|---|---:|---:|---:|---:|
| Localities | 5 | 0 | 5 | 0 |
| AQI (24H) | 9,722 station-days (`68,054` obs) | 0 | 68,054 | 0 |
| Education | 186 | 0 | 186 | 0 |
| Healthcare | 274 | 0 | 274 | 0 |
| Green Cover (NDVI) | 15 | 0 | 15 | 0 |
| Green Spaces (OSM) | 962 raw elements | 397 (overlapping buffers) | 565 | 0 |
| Operational Transit | 38 + 575 | 0 | 613 | 0 |
| Crime Context | 1,255 | 0 | 1,255 | 0 |
| Property Prices (`99acres`) | 167 | 0 | 167 (`0` public) | 0 |
| Market Benchmarks | 57 NHB + 61 RBI | 1 (exact RBI `2020-Q3` dup) | 117 | 0 |
| Derived `locality_accessibility` | — | — | 4,619 | 0 |

## 2. Geospatial & API Verification

- **Spatial:** `0` invalid geometries, `0` wrong SRIDs; AQI & Transit PostGIS distances match Phase 2 `geopy` with `0.0000 km` diff; Vasundhara `1.827 km` vs `1.58 km` discrepancy documented.
- **Publication Gate:** `PublicationPolicy` + `public_property_price_observations` view verified across `/property-prices`, `/overview`, `/compare`, and `/sources`.

# Phase 3, Task 3.4 — Dataset Ingestion & Reconciliation Matrix

| # | Pipeline | Dataset Code | Input Rows | Normalized | Collapsed Dups | Inserted / Updated (Run 1) | Run 2 Skipped | DB Total | Status |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| 1 | `locality` | `osm_validated_localities_v1` | 5 | 5 | 0 | 5 (upd) | 5 (upd) | 5 | **IMPLEMENTED AND VERIFIED** |
| 2 | `aqi` | `cpcb_historical_24h_v1` | 9,722 | 68,054 | 0 | 68,054 | 68,054 | 68,054 | **IMPLEMENTED AND VERIFIED** |
| 3 | `education` | `osm_education_v1` | 186 | 186 | 0 | 186 | 186 | 186 | **IMPLEMENTED AND VERIFIED** |
| 4 | `healthcare` | `osm_healthcare_v1` | 274 | 274 | 0 | 274 | 274 | 274 | **IMPLEMENTED AND VERIFIED** |
| 5 | `green_cover` | `sentinel2_ndvi_v1` | 15 | 15 | 0 | 15 | 15 | 15 | **IMPLEMENTED AND VERIFIED** |
| 6 | `green_spaces` | `osm_green_spaces_v1` | 962 | 962 | 397 | 565 | 565 | 565 | **IMPLEMENTED AND VERIFIED** |
| 7a | `transit` | `osm_transit_stations_v1` | 38 | 38 | 0 | 38 | 38 | 38 (613 total) | **IMPLEMENTED AND VERIFIED** |
| 7b | `transit` | `osm_road_corridors_v1` | 575 | 575 | 0 | 575 | 575 | 575 (613 total) | **IMPLEMENTED AND VERIFIED** |
| 8 | `crime` | `crime_ghaziabad_historical_v1` | 1,255 | 1,255 | 0 | 1,255 | 1,255 | 1,255 | **IMPLEMENTED AND VERIFIED** |
| 9 | `property_prices` | `99acres_asking_prices_v1` | 167 | 167 | 0 | 167 (gated) | 167 | 167 (`0` public) | **IMPLEMENTED AND VERIFIED** *(Public API Gated)* |
| 10a | `market_benchmarks` | `nhb_residex_ghaziabad_v1` | 57 | 57 | 0 | 57 | 57 | 57 (117 total) | **IMPLEMENTED AND VERIFIED** |
| 10b | `market_benchmarks` | `rbi_hpi_delhi_v1` | 61 | 61 | 1 | 60 | 60 | 60 (117 total) | **IMPLEMENTED AND VERIFIED** |

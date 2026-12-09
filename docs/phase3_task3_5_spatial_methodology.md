# Phase 3, Task 3.5 — Spatial Methodology & CRS Reference

1. **Coordinate Reference Systems:** All spatial columns in PostgreSQL/PostGIS use `EPSG:4326` (WGS84) with GiST spatial indexes. Raster NDVI processing in Phase 2 used `EPSG:32643` (`1.5 km` circular buffers).
2. **Distance Method:** PostGIS `ST_Distance(a::geography, b::geography) / 1000.0` (WGS84 ellipsoidal straight-line geodesic distance in kilometers), matching Phase 2 `geopy.distance.geodesic`.
3. **Disclosure Rules:**
   - Straight-line geodesic proximity is **never** labeled as walking, driving, or public-transit travel time.
   - `Mohan Nagar` retains `coordinate_confidence = 'low'` (OSM `node:6397652318` metro proxy) and `boundary_geom = NULL`.
   - `Pratap Vihar` (`5.055 km` to nearest CPCB station) retains explicit `Poor coverage (>5 km gap)` disclosure.
   - `NDVI` (`green_cover_observations`) and OSM parks (`green_spaces`) remain separate evidence layers.
   - Operational `transit_infrastructure` (`INFRA-01`–`07`) remains strictly separate from proposed `infrastructure_projects` (`INFRA-08`/`09`).

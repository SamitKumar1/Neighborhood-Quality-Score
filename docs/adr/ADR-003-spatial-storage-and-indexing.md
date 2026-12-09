# ADR-003: Spatial Storage and Indexing Strategy

- **Status:** Proposed
- **Date:** 2026-12-08
- **Related Files:** `database/init.sql`, `docs/phase3_architecture.md`

## Context
Phase 2 spatial datasets use `EPSG:4326` (WGS84) GeoJSON/CSV coordinates, and `green_cover` uses `EPSG:32643` for `1.5 km` raster buffers. We must decide how geometries are stored and indexed in PostgreSQL/PostGIS.

## Options Considered
1. **PostGIS `Geometry(..., 4326)` columns with GIST indexes**, casting to `::geography` for WGS84 ellipsoidal meter distances (`ST_Distance`, `ST_DWithin`), and serializing GeoJSON at the API boundary via `ST_AsGeoJSON` / `shapely`.
2. **Storing raw GeoJSON text/JSONB blobs** as the primary spatial column.

## Decision
Store spatial geometries as **PostGIS `Geometry(..., 4326)` with GIST indexes**, using `::geography` casts for accurate WGS84 geodesic distances in meters, and generate GeoJSON at the service/API boundary.

## Consequences
- Supports fast spatial filtering (`1 km`, `3 km`, `5 km` buffers) via PostGIS GIST indexes.
- Matches Phase 2 `geopy.distance.geodesic` WGS84 ellipsoidal distances.
- Keeps `EPSG:32643` confined to raster/NDVI pixel processing (`green_cover`).

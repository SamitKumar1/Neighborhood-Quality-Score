# Phase 4, Task 4.3 — Interactive Geospatial Map Documentation

**Date:** 2026-12-09  
**Mapping Engine:** MapLibre GL JS (`maplibre-gl`)  
**Route:** `/map` (`frontend/src/features/locality/MapExplorerPage.tsx`)

---

## 1. Canonical Locality References & Boundaries

- All 5 pilot localities (`Vasundhara`, `Vaishali`, `Indirapuram`, `Pratap Vihar`, `Mohan Nagar`) render from `GET /api/v1/localities`.
- No polygon boundaries are fabricated (`boundary_availability_status = 'unavailable'`).
- **Mohan Nagar** is rendered with a rose marker and an explicit **Low Geographic Confidence Proxy** disclosure banner.

## 2. Ten Independently Switchable Map Layers

| # | Layer ID | Data Source Endpoint | Geometry & Clustering |
|---|---|---|---|
| 1 | `education` | `GET /api/v1/localities/{id}/schools` | Point (clustered GeoJSON) |
| 2 | `hospitals` | `GET /api/v1/localities/{id}/healthcare` (`category=hospital`) | Point (clustered GeoJSON) |
| 3 | `clinics` | `GET /api/v1/localities/{id}/healthcare` (`clinic`, `doctors`, `centre`) | Point (clustered GeoJSON, separate from hospitals) |
| 4 | `green_spaces` | `GET /api/v1/localities/{id}/green-cover` (`osm_green_spaces`) | Polygon + Point (`ST_AsGeoJSON` from PostGIS) |
| 5 | `ndvi` | `GET /api/v1/localities/{id}/green-cover` (`satellite_vegetation`) | `1.5 km` dashed Sentinel-2 analysis buffer ring + summary overlay |
| 6 | `metro` | `GET /api/v1/localities/{id}/transit` (`metro_station`) | Point (`ST_AsGeoJSON` from PostGIS) |
| 7 | `rrts` | `GET /api/v1/localities/{id}/transit` (`rrts_station`) | Point (`ST_AsGeoJSON` from PostGIS) |
| 8 | `roads` | `GET /api/v1/localities/{id}/transit` (`expressway`, `elevated_road`, `arterial_road`) | `LineString` (`ST_AsGeoJSON` from PostGIS) |
| 9 | `aqi_stations` | `GET /api/v1/localities/{id}/aqi` (`station_associations`) | Point (`ST_Distance` from PostGIS) |
| 10 | `future_infra` | `GET /api/v1/localities/{id}/future-infrastructure` | Dashed proposed overlay (`INFRA-08`/`09` DPR pending — no fabricated corridor lines) |

*(Crime statistics remain macro district/city context only and are never plotted as locality pins.)*

## 3. Accessibility & Distance Integrity

- Zero distances are computed in the browser; `FeatureDetailsPanel` and `AccessibilitySummaryPanel` display backend PostGIS `distance_km` values verbatim with explicit `"Straight-line WGS84 geodesic distance (not road travel time)"` disclosures.

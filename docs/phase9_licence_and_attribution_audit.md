# Phase 9 — Task 9.2: Third-Party Licence & Attribution Audit

**Document ID:** `docs/phase9_licence_and_attribution_audit.md`  
**Date:** `2026-12-11`  
**Repository Code Licence:** MIT (`LICENSE` — applies to original code only, not third-party data)

---

## 1. Software Dependency Licences

| Component | Key Packages | Licence | Audit Notes |
|---|---|---|---|
| **Backend (Python)** | FastAPI, Pydantic, SQLAlchemy, Alembic, GeoAlchemy2, Shapely, Psycopg, NumPy, Pandas, Requests, Geopy, Uvicorn | MIT / BSD-3-Clause / LGPL-3.0 (`psycopg`) | Compatible with MIT repository code; `requirements.txt` pinned (`17` packages). |
| **Frontend (JS/TS)** | React 19, React Router 7, Tailwind CSS 4, Vite 8 | MIT | `npm audit --omit=dev` = `0` vulnerabilities. |
| **Mapping & Charts** | `maplibre-gl` (`6.21.0`), `plotly.js-dist-min` (`4.3.1`) | BSD-3-Clause (MapLibre), MIT (Plotly) | Notices surfaced on `/sources` and in-map overlays. |
| **Database** | PostgreSQL 16 + PostGIS 3.4 | PostgreSQL License / GPL-2.0+ (PostGIS server) | Runtime container only; not bundled as proprietary library. |

---

## 2. Seeded Snapshot & Data Licensing / Attribution Note

- **Snapshot Date:** `2026-12-11` (`v0.1-frozen`)
- **Publicly Eligible Datasets (`16`):**
  - **OpenStreetMap (`ODbL 1.0`):** `osm_validated_localities_v1`, `osm_education_v1`, `osm_healthcare_v1`, `osm_green_spaces_v1`, `osm_transit_stations_v1`, `osm_road_corridors_v1`. Attribution: `© OpenStreetMap contributors (ODbL)`.
  - **Copernicus Sentinel-2 (`ESA Copernicus Sentinel Data Terms`):** `sentinel2_ndvi_v1`. Attribution: `Contains modified Copernicus Sentinel data`.
  - **Indian Government & Institutional Sources (`GODL-India` / Official Public Releases):** `cpcb_historical_24h_v1`, `cpcb_historical_1h_vasundhara_2022_v1`, `datagovin_realtime_aqi_v1`, `crime_ghaziabad_historical_v1`, `nhb_residex_ghaziabad_v1`, `rbi_hpi_delhi_v1`, `official_infra_register_v1`.
  - **Project-Derived Eligible Datasets:** `aqi_station_locality_distances_v1`, `infra_project_impact_sample_v1`.
- **Internal-Only / Gated Exclusions (Never Distributed in Public Snapshot or Static Fallback):**
  - `99acres_asking_prices_v1` (`gated_pending_licensing`)
  - `up_circle_rates_ghaziabad_v1` (`internal_only`)
- **Visible Attribution Verified In:** Running React app (`/sources`, footer, `InteractiveMap.tsx`, `ComparisonMap.tsx`) and `static_fallback/index.html`.

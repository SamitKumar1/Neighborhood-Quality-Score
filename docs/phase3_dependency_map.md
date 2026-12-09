# Phase 3 Dependency and Integration Map

**Date:** 2026-12-08  
**Purpose:** Maps existing vs. proposed integrations across data sources, Phase 2 processed datasets, PostGIS entities, backend services, FastAPI endpoints, spatial processing, future ML, and the frontend.

---

## 1. End-to-End Dependency Graph (Existing vs. Proposed)

```mermaid
flowchart TB
    classDef existing fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    classDef proposed fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    classDef gated fill:#fff3e0,stroke:#ef6c00,color:#e65100

    %% Existing Components
    ENV[".env / .env.example"]:::existing
    DC["docker-compose.yml (PostGIS 16-3.4)"]:::existing
    INIT["database/init.sql (postgis, pgcrypto)"]:::existing
    P2_LOC["validated_localities.json"]:::existing
    P2_DATA["Phase 2 Processed CSVs & GeoJSONs"]:::existing
    P2_99["locality_price_extended.csv (99acres)"]:::gated
    FASTAPI["backend/app/main.py (/api/v1/health)"]:::existing
    FE_STATUS["Frontend BackendStatus.tsx"]:::existing

    %% Proposed Phase 3 Components
    CFG["Unified Settings + connection.py (Task 3.2)"]:::proposed
    ALEMBIC["Alembic Migrations + SQLAlchemy/GeoAlchemy2 (Task 3.2)"]:::proposed
    PIPE["Ingestion Contracts & Pipelines (Tasks 3.3-3.4)"]:::proposed
    PG_CORE[("PostGIS Core & Indicator Tables (Task 3.2)")]:::proposed
    PG_INFRA[("infrastructure_projects & project_locality_impact")]:::proposed
    PG_PRICE[("property_price_observations (GATED)")]:::gated
    SPATIAL["Spatial Service: ST_Distance / ST_DWithin (Task 3.5)"]:::proposed
    SERVICES["Domain & Scoring-Support Services (Task 3.6)"]:::proposed
    API_V1["FastAPI /api/v1 Domain Routers (Task 3.7)"]:::proposed
    FE_APP["Frontend MapLibre + Locality UI (Phase 4)"]:::proposed
    ML["Future ML: XGBoost + SHAP (Phase 4+)"]:::proposed

    %% Existing links
    ENV --> DC
    INIT --> DC
    FE_STATUS -->|Existing HTTP GET /health| FASTAPI

    %% Proposed links
    ENV -.-> CFG
    DC -.-> ALEMBIC
    CFG -.-> ALEMBIC
    ALEMBIC -.-> PG_CORE
    ALEMBIC -.-> PG_INFRA
    ALEMBIC -.-> PG_PRICE

    P2_LOC -.-> PIPE
    P2_DATA -.-> PIPE
    P2_99 -.->|Gated ingestion| PIPE

    PIPE -.-> PG_CORE
    PIPE -.-> PG_INFRA
    PIPE -.-> PG_PRICE

    PG_CORE -.-> SPATIAL
    PG_INFRA -.-> SPATIAL
    SPATIAL -.-> SERVICES
    PG_CORE -.-> SERVICES
    SERVICES -.-> API_V1
    FASTAPI -.-> API_V1
    API_V1 -.->|Public API (99acres excluded)| FE_APP

    PG_PRICE -.->|Internal ML only if eligible| ML
    PG_CORE -.->|Temporal-aligned features| ML
```

*(Green = Implemented today; Blue = Proposed Phase 3/4; Orange = Licensing/Publication Gated.)*

---

## 2. Integration Matrix by Layer

### 2.1 Existing Component Dependencies
- `frontend/src/components/BackendStatus.tsx` → `frontend/src/services/api.ts` → `GET /api/v1/health` (`backend/app/api/health.py` via `backend/app/main.py`).
- `docker-compose.yml` → `database/init.sql` (first-boot extension creation).
- `backend/app/database/connection.py` → PostgreSQL (`psycopg` v3), currently reading `DATABASE_URL` independently of `backend/app/core/config.py` (to be unified in Task 3.2).

### 2.2 Data Source → Processed Dataset → Database Entity
- **OSM Nominatim (`validated_localities.json`)** → `localities` (5 rows, `EPSG:4326` `Point`, `coordinate_confidence`).
- **CPCB CCR (`historical_24h_consolidated.csv`, `aqi_station_locality_distances.csv`)** → `monitoring_stations`, `aqi_station_locality_mapping`, `aqi_observations`.
- **OSM Overpass (`schools.csv`, `healthcare_facilities.csv`)** → `education_facilities` (186), `healthcare_facilities` (274).
- **Sentinel-2 + WorldCover + OSM Parks (`green_cover_ndvi_sample.csv`, `green_cover_locality_summary.csv`)** → `green_cover_observations`.
- **OSM Overpass + Official Agencies (`transit_stations.csv`, `road_corridors.geojson`)** → `transit_infrastructure` (operational only).
- **NCRTC/DMRC/GDA/NHAI (`projects_register.csv`, `project_locality_impact_sample.csv`)** → `infrastructure_projects` (9), `project_locality_impact` (45).
- **NCRB + UP SCRB (`ghaziabad_crime_by_year.csv`)** → `crime_context_observations` (1,255, macro context only).
- **99acres (`locality_price_extended.csv`)** → `property_price_observations` (167, **publication-gated**).
- **NHB RESIDEX + RBI HPI (`market_benchmark_series.csv`)** → `market_benchmark_observations` (118, city-level macro).

### 2.3 Spatial Processing Dependencies (Task 3.5)
- Depends on PostGIS 3.4 (`geography` type for WGS84 ellipsoidal meters), `GeoAlchemy2`, and `Shapely`.
- `spatial_service.py` queries `localities.ref_point` against `education_facilities.geom`, `healthcare_facilities.geom`, and `transit_infrastructure.geom` using `ST_DWithin(..., radius_m)` and `ST_Distance(...)` with GIST indexes.
- `infrastructure_service.py` isolates `infrastructure_projects` (`project_status != 'operational'` or `actual_operational_date > reference_date`) from operational transit scoring.

### 2.4 Database → API → Frontend Dependencies (Task 3.7 & Phase 4)
- **Public API (`/api/v1/localities`, `/indicators`, `/infrastructure`, `/context`):** Reads from `services/` and returns Pydantic v2 envelopes with `coverage`, `confidence`, and `disclosures`.
- **Publication Gate:** `property_price_observations` (`99acres`) is excluded from public API routes until `source_datasets.publication_gate` is cleared; only `market_benchmark_observations` (`NHB RESIDEX`, `RBI HPI`) are publicly exposed.
- **Frontend (Phase 4):** Requires installing `maplibre-gl` in `frontend/package.json` and replacing `Dashboard.tsx` mock `PILOT_LOCALITIES` with `api.ts` calls.

### 2.5 Future ML Dependencies (Phase 4+)
- Reads `source_datasets.ml_eligibility` (`yes` / `conditional` / `no`).
- Features from `aqi_observations`, `green_cover_observations`, `transit_infrastructure` (gated by `actual_operational_date`), and `market_benchmark_observations` align temporally to quarterly windows, excluding partial `2026-Q4` (`Till Nov 2026`).

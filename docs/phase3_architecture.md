# Phase 3 Architecture — Neighbourhood Quality Score for NCR Homebuyers

**Status:** Proposed (Task 3.1 Deliverable — Audit & Architecture Design)  
**Date:** 2026-12-08  
**Owners:** Developer 1 (Technical & Backend Architecture) & Developer 2 (Phase 2 Data Architecture & Sources)  
**Scope:** Evidence-based audit of the existing repository and Phase 2 data assets, plus the target Phase 3 logical database, ingestion, spatial, and API architecture. **No Phase 3 code or schema has been implemented in this document.**

---

## 1. Project Overview and Final Product Objective

The **Neighbourhood Quality Score for NCR Homebuyers** platform enables homebuyers in the National Capital Region (starting with the five Ghaziabad V1 pilot localities) to:

1. Select a residential locality (`Vasundhara`, `Vaishali`, `Indirapuram`, `Pratap Vihar`, `Mohan Nagar`).
2. Explore its location and surrounding facilities on an interactive map (MapLibre GL JS).
3. Inspect transparent, evidence-backed neighbourhood quality indicators.
4. Compare multiple localities side-by-side with explicit coverage, confidence, and source limitations.
5. View **Current Quality Score** separately from **Future Score** (proposed infrastructure) and **Real Estate Growth Outlook** (asking prices, macro indices, and future ML).
6. See clearly where data is missing (`Unavailable`), geographically approximate (`Mohan Nagar` low-confidence proxy, `Pratap Vihar` `>5 km` AQI station), or macro-only (`Crime`).

---

## 2. Existing Repository Architecture

The repository is structured into four top-level domains:

- `backend/` — FastAPI skeleton (`backend/app/`), Phase 2 research & processing (`backend/research/`), `requirements.txt`, `tests/test_health.py`, and a local Python 3.13 `venv/`.
- `frontend/` — React 19 + TypeScript + Vite + Tailwind CSS 4 wireframe (`frontend/src/`) with mock data (`Dashboard.tsx`), placeholder routes (`LocalityProfile.tsx`, `Comparison.tsx`), and a live health poller (`BackendStatus.tsx`).
- `database/` — PostgreSQL/PostGIS initialization script (`database/init.sql`) and notes (`database/README.md`).
- `docs/` — Phase 1 specifications (`architecture.md`, `database-design.md`, `decisions.md`, `scoring-methodology.md`, `indicator-specification.md`), Phase 2 source research (`docs/phase-2/`), and Phase 2 synthesis audits (`locality-data-coverage.md`, `data-quality-and-source-evaluation.md`).

### System Architecture Diagram (Current vs. Proposed)

```mermaid
flowchart TB
    subgraph Current["Implemented Today (Phase 1 & 2)"]
        FE["Frontend (React 19 + Vite)<br/>Wireframe UI + Mock Data<br/>BackendStatus -> /api/v1/health"]
        BE["FastAPI App (backend/app/main.py)<br/>GET /api/v1/health only"]
        DB[("PostgreSQL 16 + PostGIS 3.4<br/>Docker service 'db'<br/>init.sql extensions only (0 tables)")]
        RES["Phase 2 Research Scripts & CSV/GeoJSON<br/>(backend/research/*)"]
        FE -->|HTTP GET /api/v1/health| BE
    end

    subgraph Proposed["Proposed Phase 3 Additions (Not Yet Implemented)"]
        ING["Ingestion & Validation Pipelines<br/>(Tasks 3.3 - 3.4)"]
        SPAT["Spatial Processing Service<br/>(Task 3.5: PostGIS / Shapely)"]
        SVC["Domain & Scoring Support Services<br/>(Task 3.6)"]
        API["FastAPI v1 Endpoints<br/>(Task 3.7: Localities, Indicators, Infra, Prices)"]
        TABLES[("Phase 3 Relational + PostGIS Tables<br/>(Task 3.2: 15+ Core, Indicator & Infra Tables)")]
        RES -->|Validated Processed Datasets| ING
        ING -->|Provenance + Quality Checks| TABLES
        TABLES <--> SPAT
        TABLES <--> SVC
        SPAT --> SVC
        SVC --> API
        FE -.->|Future HTTP JSON + GeoJSON| API
    end
```

---

## 3. Current Backend Architecture

Verified by inspecting `backend/app/`:

- **Entry point (`backend/app/main.py`):** Creates `FastAPI(title=settings.app_name)`, configures `CORSMiddleware` from `settings.frontend_origin`, and mounts `health_router` at `/api/v1`.
- **Health endpoint (`backend/app/api/health.py`):** Exposes `GET /api/v1/health` returning `{"status": "healthy", "service": "neighbourhood-quality-score"}`. Does **not** verify database connectivity.
- **Configuration (`backend/app/core/config.py`):** Uses `python-dotenv` and a plain `Settings` class with `@lru_cache def get_settings()`. Default `database_url` is `postgresql://nqs_user:change-me@localhost:5432/neighborhood_quality`.
- **Database connection (`backend/app/database/connection.py`):** Defines `Base(DeclarativeBase)`, `engine`, `SessionLocal`, `get_db()`, and `check_database_connection()` using `psycopg` (`postgresql+psycopg`). **Inconsistency:** `connection.py` reads `os.getenv("DATABASE_URL", ...)` directly with different fallback defaults (`nqs_local`, `neighbourhood_score`) instead of reading from `Settings`.
- **Empty skeleton packages:** `backend/app/models/`, `backend/app/schemas/`, and `backend/app/services/` contain only `__init__.py` and `.gitkeep`.
- **Missing backend components:** No Alembic configuration (`alembic.ini` / `alembic/`), no domain routers, no structured logging, no global exception handlers, no `pyproject.toml`, and no `Dockerfile`.

---

## 4. Current Database Architecture

Verified by inspecting `database/init.sql`, `database/README.md`, and `docker-compose.yml`:

- **Engine:** PostgreSQL 16 with PostGIS 3.4 (`postgis/postgis:16-3.4-alpine` in `docker-compose.yml`).
- **Extensions (`database/init.sql`):** `postgis`, `postgis_topology`, and `pgcrypto` are enabled via `CREATE EXTENSION IF NOT EXISTS`.
- **Tables & Migrations:** **0 tables exist.** `alembic` (`1.20.1`) is installed in `backend/venv` and listed in `backend/requirements.txt`, but no migration environment has been initialized.
- **Spatial Readiness:** PostGIS is enabled at the container initialization level (repeatable on fresh volumes only via `/docker-entrypoint-initdb.d/001-init.sql`), but `geoalchemy2` and `shapely` are not yet in `backend/requirements.txt`.

---

## 5. Current Docker Architecture

Verified by inspecting `docker-compose.yml` and `.env.example`:

- **Services defined:** Only `db` (`postgis/postgis:16-3.4-alpine`), exposing port `${POSTGRES_PORT:-5432}:5432`, mounting named volume `postgres_data` and `./database/init.sql:ro`, with a `pg_isready` healthcheck.
- **Missing services:** Neither `backend` nor `frontend` is containerized. Local development runs `uvicorn` and `vite` directly on the host.
- **Environment handling:** `.env.example` documents `APP_ENV`, `API_PORT`, `FRONTEND_ORIGIN`, `POSTGRES_*`, `DATABASE_URL`, and `AQI_API_*`. `.gitignore` excludes `.env` and `.env.*` (except `!.env.example`); `backend/.env` exists locally and is **not** tracked in git.

---

## 6. Existing Frontend Architecture

Verified by inspecting `frontend/`:

- **Stack:** React `19.3.1`, TypeScript `~6.0.3`, Vite `8.4.0`, Tailwind CSS `4.3.5`, React Router `7.18.7`.
- **Missing map/chart libraries:** `maplibre-gl` is **not** yet installed in `frontend/package.json`.
- **Pages & Components:**
  - `MainLayout.tsx`: Header navigation and `BackendStatus` indicator.
  - `BackendStatus.tsx`: Polls `GET /api/v1/health` every 30s (`http://127.0.0.1:8000/api/v1` fallback).
  - `Dashboard.tsx`: Wireframe UI using hardcoded `PILOT_LOCALITIES` mock data (`isSampleData: true`) with an explicit wireframe banner. Note: mock category names (`Environment`, `Safety`, `Infrastructure`, `Access / Transit`) do not yet reflect the Phase 2 decision separating Crime into macro context and Future Score/Real Estate into independent views.
  - `LocalityProfile.tsx` & `Comparison.tsx`: Placeholder route pages.

---

## 7. Existing Data-Processing Architecture

Phase 2 produced standalone research scripts under `backend/research/<domain>/scripts/` executed with Python 3.13 (`pandas`, `numpy`, `requests`, `geopy`, `geographiclib`):

- **AQI (`backend/research/aqi/`):** `validate_and_consolidate.py`, `calculate_station_locality_distances.py`, `fetch_aqi_data.py`, `clean_aqi_data.py`.
- **Crime (`backend/research/crime/`):** `extract_ncrb_all_years.py`, `extract_up_scrb_and_merge.py`, `validate_crime_dataset.py`, `run_final_audit.py`.
- **Schools & Healthcare (`backend/research/schools_healthcare/`):** `fetch_osm_facilities.py`, `process_facilities.py`, `run_final_facility_audit.py`.
- **Green Cover (`backend/research/green_cover/`):** `fetch_green_cover_sources.py`, `compute_green_cover_sample.py`.
- **Infrastructure (`backend/research/infrastructure/`):** `fetch_infrastructure_sources.py`, `process_infrastructure_impact.py`.
- **Real Estate Prices (`backend/research/real_estate_prices/`):** `normalize_price_data.py`, `aggregate_quarterly_prices.py`, `validate_price_dataset.py`, `final_price_data_audit.py`.
- **Water & Power (`backend/research/water_power/`):** `probe_water_power_sources.py` (confirmed unavailability).

### Data Flow Diagram (Phase 2 Sources → Phase 3 Database & API)

```mermaid
flowchart LR
    subgraph Sources["External & Raw Sources (Immutable)"]
        CPCB["CPCB CCR 24H CSVs & data.gov.in"]
        OSM["OpenStreetMap Overpass<br/>(Schools, Healthcare, Parks, Transit)"]
        S2["Copernicus Sentinel-2 L2A & ESA WorldCover"]
        NCRB["NCRB & UP SCRB District/City Reports"]
        GOV["NCRTC / DMRC / GDA / NHAI Official Dates"]
        RE["99acres (Gated) + NHB RESIDEX + RBI HPI"]
    end

    subgraph P2["Phase 2 Authoritative Processed Outputs"]
        VLOC["validated_localities.json (5)"]
        AQI_CSV["historical_24h_consolidated.csv (9,722)<br/>aqi_station_locality_distances.csv (45)"]
        FAC_CSV["schools.csv (186), healthcare_facilities.csv (274)<br/>facility_accessibility_sample.csv (60)"]
        GC_CSV["green_cover_locality_summary.csv (5)<br/>green_cover_ndvi_sample.csv (15)"]
        CR_CSV["ghaziabad_crime_by_year.csv (1,255)"]
        INF_CSV["projects_register.csv (9)<br/>transit_stations.csv (38)<br/>project_locality_impact_sample.csv (45)"]
        RE_CSV["locality_price_extended.csv (167)<br/>market_benchmark_series.csv (118)"]
    end

    subgraph P3["Phase 3 Ingestion, PostGIS & API (Proposed)"]
        ING["Idempotent Ingestion Pipelines<br/>+ Data Quality Checks"]
        PG[("PostgreSQL + PostGIS<br/>Core + Indicator + Infra Tables")]
        API["FastAPI v1<br/>(99acres Gated Until Licensing Cleared)"]
    end

    CPCB --> AQI_CSV
    OSM --> FAC_CSV
    OSM --> GC_CSV
    S2 --> GC_CSV
    NCRB --> CR_CSV
    GOV --> INF_CSV
    OSM --> INF_CSV
    RE --> RE_CSV

    VLOC --> ING
    AQI_CSV --> ING
    FAC_CSV --> ING
    GC_CSV --> ING
    CR_CSV --> ING
    INF_CSV --> ING
    RE_CSV --> ING

    ING --> PG
    PG --> API
```

---

## 8. Phase 2 Dataset Inventory & 9. Indicator-to-Dataset Mapping

| # | Indicator | Authoritative Dataset Path | Format | Rows | Geo Resolution | Temporal Resolution | Natural Key | SRID | Source & Period | Validation Status | Licensing / Gate |
|---|---|---|---|---:|---|---|---|---|---|---|---|
| 1 | **Locality Registry** | `backend/research/aqi/processed/validated_localities.json` | JSON | 5 | Point proxy / residential way | Static V1 snapshot (`2026-12-06`) | `locality` | `EPSG:4326` | OSM Nominatim | Canonical V1 (`Mohan Nagar` = `Low`) | ODbL |
| 2 | **AQI (Historical)** | `backend/research/aqi/processed/historical_24h_consolidated.csv` | CSV | 9,722 | Monitoring station (`9` stns) | Daily 24H (`2021-01-01`–`2026-11-30`) | `(station_id, date)` | `EPSG:4326` (via station table) | CPCB CCR | `Conditional` (`94.03%` 5-pollutant eligible) | Gov. India (`Not verified`) |
| 2b | **AQI (Station Mapping)** | `backend/research/aqi/processed/aqi_station_locality_distances.csv` | CSV | 45 | Locality ↔ Station geodesic | Static V1 | `(locality, station_name)` | `EPSG:4326` | Computed (`geopy`) | `Verified` (note `1.827 km` Vasundhara) | Derived |
| 3 | **Crime (Macro Context)** | `backend/research/crime/data/processed/ghaziabad_crime_by_year.csv` | CSV | 1,255 | District (`1,111`) & Metro City (`144`) | Annual (`2010–2022`) | `(year, source, area_type, area_name, crime_head)` | None (macro) | NCRB & UP SCRB | `Conditional` (`0` overlap mismatches) | Gov. India/UP (`Not verified`) |
| 4 | **Schools** | `backend/research/schools_healthcare/data/processed/schools.csv` | CSV / GeoJSON | 186 | Point / centroid | Snapshot (`2026-12-03`) | `facility_id` (`source_id`) | `EPSG:4326` | OSM Overpass | `Conditional` (`0` dups; sparse attr) | **ODbL** (attribution required) |
| 5 | **Healthcare** | `backend/research/schools_healthcare/data/processed/healthcare_facilities.csv` | CSV / GeoJSON | 274 | Point / centroid | Snapshot (`2026-12-03`) | `facility_id` (`source_id`) | `EPSG:4326` | OSM Overpass | `Conditional` (`0` dups; 7 categories) | **ODbL** (attribution required) |
| 6 | **Green Cover** | `backend/research/green_cover/data/processed/green_cover_ndvi_sample.csv` & `green_cover_locality_summary.csv` | CSV / GeoJSON | 15 / 5 | `1.5 km` circular buffer | Seasonal scenes (`2021-10-11`, `2025-04-08`, `2026-11-29`) | `(locality, season_tag, scene_id)` | `EPSG:32643` (GeoJSON `4326`) | Sentinel-2 L2A, WorldCover, OSM | `Conditional` | Copernicus, **CC-BY-4.0**, **ODbL** |
| 7 | **Operational Transit** | `backend/research/infrastructure/data/processed/transit_stations.csv` & `road_corridors.geojson` | CSV / GeoJSON | 38 stns | Station point / corridor line | Snapshot (`2026-12-06`) | `osm_id` | `EPSG:4326` | OSM Overpass + NCRTC/DMRC/GDA/NHAI | `Verified` | **ODbL** + Official dates |
| 8 | **Infrastructure Projects & Impact** | `backend/research/infrastructure/data/raw/official/projects_register.csv` & `project_locality_impact_sample.csv` | CSV | 9 / 45 | Project ↔ Locality geodesic | Lifecycle dates (`2009–2026+`) | `project_id` / `(project_id, locality)` | `EPSG:4326` | NCRTC, DMRC, GDA, NHAI | `Verified` (`INFRA-01`–`07`) / `Conditional` (`INFRA-08`–`09`) | Official public records |
| 9 | **Asking Prices (99acres)** | `backend/research/real_estate_prices/data/processed/locality_price_extended.csv` | CSV | 167 | Locality (`Flat/Apartment`, `Builder Floor`) | Quarterly (`2022-Q1`–`2026-Q4` partial) | `(locality, quarter, property_type, source)` | None | 99acres | `Conditional` (`33` missing, `9` partial) | **`Not verified` — PUBLIC API GATED** |
| 10 | **NHB RESIDEX** | `backend/research/real_estate_prices/data/processed/market_benchmark_series.csv` (subset) | CSV | 57 | City (**Ghaziabad**) | Quarterly (`2018-Q2`–`2025-Q4`) | `(index_name, geography, quarter)` | None | NHB | `Verified` | Official NHB (`Not verified` redistrib.) |
| 11 | **RBI HPI** | `backend/research/real_estate_prices/data/processed/market_benchmark_series.csv` (subset) | CSV | 61 | City (**Delhi**) | Quarterly (`2010-Q2`–`2025-Q1`) | `(index_name, geography, quarter)` | None | RBI DBIE | `Verified` | Official RBI (`Not verified` commercial) |
| 12 | **Circle Rates** | `backend/research/real_estate_prices/data/processed/circle_rate_series.csv` | CSV | 0 | SRO / Road Zone | Effective `2024-09-11` + 2025 | Header-only | None | IGRS UP / Ghaziabad NIC | `Deferred` (scanned Hindi PDFs) | Gov. UP (`Not verified`) |

**Excluded / Deferred Indicators:** `Water` and `Power` have **0** usable datasets (`Unavailable` for V1). `Samagra Shiksha UP` (`752` non-geocoded school rows) and `ghaziabad_police_stations.csv` (`25` stations, no polygons) remain separate reference datasets.

---

## 10. Proposed Logical Database Architecture

Building on `docs/database-design.md` and Phase 2 evidence, the Phase 3 logical schema separates **Core Provenance**, **Indicator Observations**, **Future Infrastructure**, and **Scoring Support**:

### Conceptual Entity Relationship Diagram

```mermaid
erDiagram
    data_sources ||--o{ source_datasets : "provides"
    source_datasets ||--o{ ingestion_runs : "loaded_by"
    ingestion_runs ||--o{ data_quality_checks : "validated_by"

    localities ||--o{ aqi_station_locality_mapping : "mapped_to"
    monitoring_stations ||--o{ aqi_station_locality_mapping : "serves"
    monitoring_stations ||--o{ aqi_observations : "records"

    localities ||--o{ green_cover_observations : "measured_for"
    localities ||--o{ property_price_observations : "observed_in"
    localities ||--o{ project_locality_impact : "impacted_by"
    infrastructure_projects ||--o{ project_locality_impact : "affects"

    localities ||--o{ score_snapshots : "scored_in"
    score_snapshots ||--o{ score_components : "composed_of"

    data_sources {
        uuid source_id PK
        text name
        text publisher
        text license_status
        text attribution_text
    }
    source_datasets {
        uuid dataset_id PK
        uuid source_id FK
        text dataset_key
        text ml_eligibility
        text publication_gate
    }
    localities {
        text locality_id PK
        text name
        geometry ref_point
        text coordinate_confidence
        text coordinate_source
    }
    infrastructure_projects {
        text project_id PK
        text project_name
        text project_type
        text project_status
        date actual_operational_date
    }
    project_locality_impact {
        uuid impact_id PK
        text project_id FK
        text locality_id FK
        numeric distance_km
        text confidence
    }
```

### Entity Mapping Summary

| Group | Logical Entity | Why Required | Phase 2 Feed | Likely PK | Key Fields |
|---|---|---|---|---|---|
| **Core** | `localities` | Canonical V1 registry | `validated_localities.json` | `locality_id` (`slug`) | `name`, `ref_point` (`Geometry(Point,4326)`), `coordinate_confidence`, `coordinate_source`, `validation_note`, `boundary_geom` (nullable) |
| **Core** | `data_sources` | Publisher & license tracking | `data-quality-and-source-evaluation.md` | `source_id` | `name`, `publisher`, `source_url`, `license_type`, `license_status`, `attribution_text` |
| **Core** | `source_datasets` | Dataset registry + ML/pub gates | Master register + temporal audit | `dataset_id` | `source_id`, `dataset_key`, `file_path`, `geographic_resolution`, `temporal_resolution`, `ml_eligibility`, `ml_eligibility_reason`, `ml_eligibility_reviewed_at`, `ml_eligibility_source`, `publication_gate` |
| **Core** | `ingestion_runs` | Reproducible ETL audit trail | Task 3.3–3.4 pipelines | `run_id` | `dataset_id`, `started_at`, `finished_at`, `status`, `rows_read`, `rows_inserted`, `checksum` |
| **Core** | `data_quality_checks` | Automated post-load assertions | Audit scripts | `check_id` | `run_id`, `check_name`, `status`, `details_json` |
| **Indicator** | `monitoring_stations` & `aqi_station_locality_mapping` | Independent CPCB stations + distances | `aqi_station_locality_distances.csv` | `station_id` / `(station_id, locality_id)` | `station_name`, `location` (`Point,4326`), `distance_km`, `assignment_method` |
| **Indicator** | `aqi_observations` | Daily 24H station pollutants | `historical_24h_consolidated.csv` | `(station_id, observed_date)` | `pm25`, `pm10`, `no2`, `so2`, `nh3`, `co_24h`, `ozone_24h`, `eligible_5pollutant`, `computed_aqi`, `run_id` |
| **Indicator** | `education_facilities` | Geocoded OSM education POIs | `schools.csv` | `facility_id` | `source_id`, `facility_name`, `facility_type`, `education_level`, `ownership`, `geom` (`Point,4326`), `run_id` |
| **Indicator** | `healthcare_facilities` | Geocoded OSM healthcare POIs (7 types) | `healthcare_facilities.csv` | `facility_id` | `source_id`, `facility_name`, `facility_type`, `ownership`, `capacity`, `geom` (`Point,4326`), `run_id` |
| **Indicator** | `green_cover_observations` | Seasonal NDVI, WorldCover & OSM park metrics | `green_cover_ndvi_sample.csv`, `green_cover_locality_summary.csv` | `(locality_id, season_tag, scene_id)` | `acquisition_date`, `buffer_km`, `mean_ndvi`, `veg_pct_gt_0_20`, `tree_cover_pct`, `osm_parks_in_buffer`, `osm_park_area_pct`, `run_id` |
| **Indicator** | `transit_infrastructure` | Operational Metro/RRTS stations & road corridors | `transit_stations.csv`, `road_corridors.geojson` | `osm_id` | `name`, `mode`, `network`, `line`, `geom` (`Geometry,4326`), `is_operational`, `run_id` |
| **Indicator** | `crime_context_observations` | District & Metro City macro context only | `ghaziabad_crime_by_year.csv` | `(year, source, area_type, area_name, crime_head)` | `cases_registered`, `report_name`, `page_number`, `run_id` |
| **Indicator** | `property_price_observations` | Locality asking prices (**99acres gated**) | `locality_price_extended.csv` | `(locality_id, quarter, property_type, source)` | `average_price_per_sqft`, `price_type`, `area_basis`, `observation_period`, `is_partial_quarter`, `run_id` |
| **Indicator** | `market_benchmark_observations` | City-level NHB RESIDEX & RBI HPI | `market_benchmark_series.csv` | `(index_name, geography, quarter)` | `geographic_resolution`, `base_year`, `index_value`, `price_basis`, `run_id` |
| **Future Infra** | `infrastructure_projects` | Lifecycle tracking (`INFRA-01`–`09`+) | `projects_register.csv` | `project_id` | `project_name`, `infrastructure_type`, `project_status`, `announcement_date`, `approval_date`, `construction_start_date`, `expected_operational_date`, `actual_operational_date`, `source_id`, `last_verified_at` |
| **Future Infra** | `project_locality_impact` | M:N project-to-locality impact | `project_locality_impact_sample.csv` | `(project_id, locality_id)` | `distance_km`, `distance_methodology`, `impact_type`, `impact_description`, `confidence`, `evidence_ref`, `verified_at` |
| **Score Support** | `score_snapshots` & `score_components` | Versioned, reproducible scores (Phase 3/4) | Scoring service outputs | `snapshot_id` / `(snapshot_id, indicator_key)` | `locality_id`, `score_type` (`current`/`future`), `methodology_version`, `overall_score`, `coverage_pct`, `confidence_tier`, `availability_status` |

---

## 11. Infrastructure Project Lifecycle Architecture & 12. Project-to-Locality Design

- **Strict separation:** `transit_infrastructure` holds **operational** physical geometries (`Point`/`LineString`) used by Current Quality Score proximity calculations. `infrastructure_projects` tracks the **lifecycle** of projects (`proposed`, `announced`, `approved`, `under_construction`, `testing`, `operational`, `on_hold`, `cancelled`) and their `actual_operational_date`.
- **Lifecycle transition:** Only when a project's `project_status = 'operational'` AND `actual_operational_date <= reference_date` may its physical geometry be linked/promoted into `transit_infrastructure` for Current Quality Score or historical ML features. Proposed projects (`INFRA-08`, `INFRA-09`) remain isolated in `infrastructure_projects` + `project_locality_impact`.
- **Many-to-many (`project_locality_impact`):** Captures `distance_km`, `distance_methodology` (e.g., `wgs84_geodesic_to_nearest_station`), `impact_type`, `impact_description`, `confidence`, `evidence_ref`, and `verified_at`. The existing `project_locality_impact_sample.csv` (`45` links across `INFRA-01`–`09` × `5` localities) serves as a preliminary Phase 2 structural sample rather than an independently verified Future Score impact calculation.

---

## 13. Data Provenance Architecture

Every observation table links to `ingestion_runs` (`run_id`) → `source_datasets` (`dataset_id`) → `data_sources` (`source_id`). Original source identifiers (`source_id` / `osm_id` / `station_id` / `project_id`), `collected_at`, and `source_updated_at` are preserved without overwriting raw values.

---

## 14. Geographic Data Architecture

- **Canonical V1 Coordinates:** Seeded exclusively from `validated_localities.json` (`EPSG:4326`).
- **Low-Confidence Flag:** `Mohan Nagar` (`28.6785372, 77.3840026`, OSM `node:6397652318` metro proxy) is flagged `coordinate_confidence = 'Low'` in `localities` and propagated to all spatial API responses.
- **Distance & CRS:** Point/corridor distances use WGS84 ellipsoidal geodesic (`ST_Distance(::geography)` in PostGIS, matching `geopy.distance.geodesic`). Raster/buffer green cover uses `EPSG:32643` (UTM Zone 43N) for `1.5 km` circular buffers and stores `EPSG:4326` GeoJSON/polygons for display.
- **No Boundary Fabrication:** Point references are never labeled as official municipal ward boundaries.

---

## 15. Temporal Data Architecture

- **Explicit granularity:** Instantaneous/daily (`observed_date` for AQI), snapshot (`source_updated_at` for OSM), seasonal (`season_tag` + `acquisition_date` for Sentinel-2), annual (`year` for Crime), and quarterly (`quarter` + `observation_period` + `is_partial_quarter` for Real Estate).
- **Look-ahead prevention:** `INFRA-04` (`2023-10-20`) and `INFRA-05` (`2026-02-22`) are gated by `actual_operational_date`; `2026-Q4` property prices (`Till Nov 2026`) are flagged `is_partial_quarter = true`.

---

## 16. Data Quality and Missingness Representation

- **Zero-imputation prohibition:** Missing values are stored as SQL `NULL`, never `0`.
- **Explicit status enums:** `availability_status` (`available`, `partial`, `macro_context_only`, `unavailable`, `deferred`) and `confidence_tier` (`high`, `medium`, `low`) are stored on `score_components` and `source_datasets`.
- **Water & Power:** Represented explicitly as `unavailable` in API/score metadata rather than omitted silently or zero-filled.

---

## 17. ML Eligibility Metadata

`source_datasets` will store the Phase 2 temporal-alignment verdict:
- `ml_eligibility`: `'yes' | 'conditional' | 'no'`
- `ml_eligibility_reason`: Text explanation (e.g., `EXPERIMENTAL_PIPELINE_ONLY: 167 rows, 33 missing cells, 2026-Q4 partial`).
- `ml_eligibility_reviewed_at`: Timestamp (`2026-12-06`).
- `ml_eligibility_source`: Document reference (e.g., `price_data_final_audit.md`).

**Three distinct gates:**
1. **ML Eligibility:** Can the dataset be used in historical backtesting/training without look-ahead leakage?
2. **Current/Future Score Eligibility:** Is it valid for neighbourhood livability scoring? (e.g., Crime = No, Macro Only; `INFRA-08/09` = Future Only).
3. **Public Publication Eligibility (`publication_gate`):** Can raw/derived values be served on a public API? (`99acres` = `gated_pending_licensing`; OSM = `public_with_odbl_attribution`).

---

## 18. Current Quality Score vs. Future Score & 19. Real Estate Growth Outlook Separation

- **Current Quality Score:** Uses only operational/verified indicators (`AQI`, `Schools`, `Healthcare`, `Green Cover`, `Operational Transit INFRA-01..07`).
- **Future Score:** Isolated to `INFRA-08` and `INFRA-09` (`infrastructure_projects` + `project_locality_impact`) with DPR-pending disclosures.
- **Real Estate Growth Outlook:** Isolated to `property_price_observations` (gated) and `market_benchmark_observations` (`NHB RESIDEX` Ghaziabad, `RBI HPI` Delhi). Never mixed into livability scores.

---

## 20. API Architecture Direction

- **Versioning:** Preserve `/api/v1` prefix (`backend/app/main.py`).
- **Standard Envelope:** Every locality/indicator endpoint returns `data`, `coverage` (`availability_status`, `confidence_tier`), `provenance` (`source`, `observed_period`), and `disclosures` (e.g., Mohan Nagar proxy warning, ODbL/CC-BY-4.0 attribution, geodesic proximity caveat).
- **99acres Gate:** Public endpoints must **not** expose `property_price_observations` sourced from `99acres` until `publication_gate` is cleared; expose only `NHB RESIDEX` / `RBI HPI` macro benchmarks or a feature-flagged internal-only research endpoint.

---

## 21. External Data and Licensing Limitations

- **OSM (ODbL):** Mandatory `© OpenStreetMap contributors` (`https://www.openstreetmap.org/copyright`) in API/UI.
- **ESA WorldCover / Copernicus Sentinel-2:** Mandatory `CC-BY-4.0` / Copernicus attribution.
- **99acres:** Proprietary; redistribution/display terms **`Not verified`** — hard-gated from public API exposure before Task 3.7.
- **Government Portals (CPCB, NCRB, UP SCRB, NHB, RBI, Samagra Shiksha UP):** Publicly accessible, commercial API redistribution terms `Not verified` — retain full source URLs and publisher attribution.
- **UP Circle Rates:** Scanned Hindi PDFs (`0` extracted rows); deferred.

---

## 22. Identified Architectural Gaps

1. **Config vs. Connection split:** `backend/app/core/config.py` and `backend/app/database/connection.py` define conflicting `DATABASE_URL` fallbacks.
2. **No Alembic migrations:** `alembic` is installed, but no `alembic.ini` or migration scripts exist.
3. **Missing spatial Python dependencies:** `geoalchemy2` and `shapely` are missing from `backend/requirements.txt`.
4. **Pytest discovery conflict:** Running `pytest` without `tests/` collects `backend/research/aqi/archive/test_aqi_formats.py` and errors; no `pyproject.toml` configures `testpaths`.
5. **Health endpoint:** `/api/v1/health` does not check PostgreSQL connectivity.
6. **Frontend:** `maplibre-gl` is not installed; `Dashboard.tsx` uses mock data with outdated category groupings (`Safety`).
7. **Doc coordinate-transition discrepancy:** `docs/locality-data-coverage.md` cites earlier exploratory AQI distances from `station_coverage.md` (`1.58 km` Vasundhara, `1.39 km` Indirapuram, `2.64 km` Mohan Nagar), whereas the authoritative `calculate_station_locality_distances.py` / `aqi_locality_coverage.csv` outputs computed from canonical `validated_localities.json` are `1.827 km`, `1.099 km`, and `3.302 km` respectively (historical evidence in `station_coverage.md` is preserved intact).

---

## 23. Recommended Architecture Decisions

Detailed in `docs/adr/`:
- **ADR-001:** Alembic for PostgreSQL/PostGIS schema migrations.
- **ADR-002:** SQLAlchemy 2.x + GeoAlchemy2 + `psycopg` v3 for ORM and spatial queries.
- **ADR-003:** PostGIS `Geometry(..., 4326)` storage with GIST indexes; GeoJSON serialized at the API boundary.
- **ADR-004:** Unified `Settings` configuration (`pydantic-settings`) across FastAPI and SQLAlchemy.
- **ADR-005:** Modular `backend/app/pipelines/` ingestion layer with `ingestion_runs` provenance contracts.
- **ADR-006:** `/api/v1` API envelope with mandatory disclosures and `99acres` publication gate.
- **ADR-007:** `pyproject.toml` pytest configuration (`testpaths = ["tests"]`) + Docker PostGIS integration tests.

---

## 24. Dependencies and Integration Points

See [`phase3_dependency_map.md`](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/docs/phase3_dependency_map.md) for the full component, dataset-to-entity, and API integration graph.

---

## 25. Risks and Unresolved Questions

1. **99acres licensing:** Blocks public exposure of locality price trends in Task 3.7 unless cleared or replaced.
2. **Official ward boundaries:** Lack of GDA/GNN polygons leaves `Mohan Nagar` at `Low` confidence.
3. **CPCB AQI rounding/capping:** Continuous float boundary handling and `>500` capping must be confirmed before Task 3.6 scoring support.
4. **Open decisions in `decisions.md`:** Numerical indicator weights and normalization curves remain pending until Phase 3/4 scoring implementation.

# Phase 3 Existing-File Inventory

**Date:** 2026-12-08  
**Purpose:** Actionable inventory of existing backend, database, Docker, frontend, script, test, Phase 2 dataset, documentation, and configuration files, indicating status and Phase 3 reusability.

---

## 1. Backend, Database, Docker & Configuration

| File Path | Category | Purpose | Current Status | Phase 3 Task | Reusable? | Important Dependencies | Notes / Limitations |
|---|---|---|---|---|---|---|---|
| `backend/app/main.py` | Backend | FastAPI app, CORS, `/api/v1` router | Working (`health` only) | 3.7 | Yes (extend) | `fastapi`, `config.py`, `health.py` | Mount domain routers here |
| `backend/app/core/config.py` | Config | Env-based `Settings` class | Working, unused by DB | 3.2 | Yes (refactor) | `python-dotenv` | Conflicts with `connection.py` DB defaults; migrate to `pydantic-settings` |
| `backend/app/database/connection.py` | Database | SQLAlchemy 2 engine, `Base`, `get_db()` | Working, standalone | 3.2 | Yes (refactor) | `sqlalchemy`, `psycopg` | Reads `os.getenv` directly instead of `Settings` |
| `backend/app/api/health.py` | Backend | `GET /api/v1/health` | Working | 3.7 | Yes (extend) | `fastapi` | Add optional DB connectivity check |
| `backend/app/models/__init__.py` | Backend | ORM models package | Empty skeleton | 3.2 | Yes (populate) | `sqlalchemy`, `geoalchemy2` | Target for all Phase 3 ORM models |
| `backend/app/schemas/__init__.py` | Backend | Pydantic schemas package | Empty skeleton | 3.3, 3.6 | Yes (populate) | `pydantic` | Target for ingestion & API schemas |
| `backend/app/services/__init__.py` | Backend | Domain services package | Empty skeleton | 3.5, 3.6 | Yes (populate) | `sqlalchemy`, `shapely` | Target for spatial, AQI, scoring-support services |
| `backend/requirements.txt` | Config | Python dependencies (9 unpinned) | Incomplete | 3.2 | Yes (extend) | `pip` | Missing `geoalchemy2`, `shapely`, `pydantic-settings`, `pandas`, `geopy`; `alembic` listed but unconfigured |
| `backend/tests/test_health.py` | Tests | Health endpoint test | Passing (`PYTHONPATH=.`) | 3.8 | Yes | `pytest`, `httpx`, `app.main` | Requires `PYTHONPATH=.` or `pyproject.toml` `testpaths` |
| `database/init.sql` | Database | Enables `postgis`, `postgis_topology`, `pgcrypto` | Working | 3.2 | Yes (keep) | PostGIS 3.4 | Runs only on fresh Docker volume initialization |
| `database/README.md` | Docs | Explains `init.sql` & migrations | Accurate | 3.2 | Yes | — | Documents Alembic policy |
| `docker-compose.yml` | Docker | Runs `postgis/postgis:16-3.4-alpine` `db` | Working | 3.2, 3.8 | Yes | `.env` | Only `db` service; no `backend` or `frontend` container |
| `.env.example` | Config | Template env vars | Complete | 3.2 | Yes | — | `backend/.env` exists locally and is gitignored |

---

## 2. Frontend Files

| File Path | Category | Purpose | Current Status | Phase 3 Task | Reusable? | Important Dependencies | Notes / Limitations |
|---|---|---|---|---|---|---|---|
| `frontend/package.json` | Config | React 19, TS, Vite, Tailwind 4, Router 7 | Working | Phase 4 | Yes | `npm` | `maplibre-gl` not yet installed |
| `frontend/src/services/api.ts` | Frontend | Typed HTTP client (`getHealth`) | Working | 3.7, Phase 4 | Yes (extend) | `VITE_API_BASE_URL` | Ready for `/api/v1` locality/indicator endpoints |
| `frontend/src/components/BackendStatus.tsx` | Frontend | Live `/api/v1/health` badge | Working | 3.7 | Yes | `api.ts` | Polls every 30s |
| `frontend/src/pages/Dashboard.tsx` | Frontend | Wireframe dashboard | Mock data (`isSampleData`) | Phase 4 | Partial | `types/locality.ts` | Uses outdated mock categories (`Safety`); replace with API |
| `frontend/src/pages/LocalityProfile.tsx` | Frontend | Locality detail route | Placeholder | Phase 4 | Yes (replace) | `react-router-dom` | — |
| `frontend/src/pages/Comparison.tsx` | Frontend | Comparison route | Placeholder | Phase 4 | Yes (replace) | `react-router-dom` | — |

---

## 3. Reusable Phase 2 Processing & Audit Scripts

| File Path | Category | Purpose | Current Status | Phase 3 Task | Reusable? | Important Dependencies | Notes / Limitations |
|---|---|---|---|---|---|---|---|
| `backend/research/aqi/scripts/validate_and_consolidate.py` | Script (AQI) | Consolidates CPCB 24H CSVs | Complete | 3.4 | Reference / Reuse logic | `pandas` | Keep Phase 2 script untouched; import/port logic to `pipelines/` |
| `backend/research/aqi/calculate_station_locality_distances.py` | Script (AQI) | WGS84 geodesic station-locality distances | Complete | 3.5 | Reference / Reuse logic | `geopy`, `validated_localities.json` | Benchmark for PostGIS `ST_Distance(::geography)` |
| `backend/research/aqi/archive/test_aqi_formats.py` | Script (AQI) | Manual format test | Broken under `pytest` | 3.2 | No (archive) | — | Causes `pytest` fixture error if `tests/` not isolated |
| `backend/research/crime/scripts/validate_crime_dataset.py` | Script (Crime) | Validates crime CSV & police stations | Complete | 3.3, 3.4 | Yes (reuse rules) | `pandas` | Enforces `0` null/dup checks |
| `backend/research/schools_healthcare/scripts/process_facilities.py` | Script (Facilities) | Normalizes OSM facilities & buffers | Complete | 3.4, 3.5 | Partial (fix NaN bug) | `geopy` | Line 225 `NaN` truthiness bug for unnamed hospitals; fix in Phase 3 |
| `backend/research/schools_healthcare/scripts/run_final_facility_audit.py` | Script (Facilities) | Reproducible facility & distance audit | Complete | 3.5, 3.8 | Yes (reference) | `geopy`, `pandas` | Ideal oracle for Task 3.5 spatial tests |
| `backend/research/green_cover/scripts/compute_green_cover_sample.py` | Script (Green) | Sentinel-2 NDVI, WorldCover & OSM parks | Complete | 3.4 | Reference | `numpy`, `EPSG:32643` | Pre-computed CSVs ingested in Phase 3 |
| `backend/research/infrastructure/scripts/process_infrastructure_impact.py` | Script (Infra) | Separates `Current` vs `Proposed` & computes impact | Complete | 3.4, 3.5 | Yes (reuse logic) | `geopy`, `projects_register.csv` | Models `INFRA-01..09` lifecycle gating |
| `backend/research/real_estate_prices/scripts/final_price_data_audit.py` | Script (Prices) | Audits 99acres, NHB, RBI, Circle Rate PDFs | Complete | 3.3, 3.4 | Yes (reuse checks) | `pandas` | Enforces partial-quarter & missingness rules |

---

## 4. Authoritative Phase 2 Processed Datasets

| File Path | Category | Purpose | Current Status | Phase 3 Task | Reusable? | Notes / Limitations |
|---|---|---|---|---|---|---|
| `backend/research/aqi/processed/validated_localities.json` | GeoJSON/JSON | Canonical 5 V1 locality coords | Verified (`2026-12-06`) | 3.3 | Yes (seed `localities`) | `Mohan Nagar` = `Low` confidence proxy |
| `backend/research/aqi/processed/historical_24h_consolidated.csv` | Dataset (AQI) | 9,722 CPCB 24H station-days | Verified (`94.03%` 5-pollutant) | 3.4 | Yes (`aqi_observations`) | `CO`/`O3` 24H excluded from AQI; `Pb` absent |
| `backend/research/aqi/processed/aqi_station_locality_distances.csv` | Dataset (AQI) | 45 station-locality geodesic pairs | Verified | 3.4, 3.5 | Yes (`aqi_station_locality_mapping`) | Vasundhara = `1.827 km` (vs `1.58 km` in older doc) |
| `backend/research/crime/data/processed/ghaziabad_crime_by_year.csv` | Dataset (Crime) | 1,255 district (`1,111`) & city (`144`) rows | Verified (`2010–2022`) | 3.4 | Yes (`crime_context_observations`) | Macro context only; never locality-scored |
| `backend/research/schools_healthcare/data/processed/schools.csv` | Dataset (Edu) | 186 geocoded OSM education POIs | Verified (`0` dups) | 3.4 | Yes (`education_facilities`) | ODbL attribution; `Samagra Shiksha` kept separate |
| `backend/research/schools_healthcare/data/processed/healthcare_facilities.csv` | Dataset (Health) | 274 geocoded OSM healthcare POIs | Verified (`0` dups) | 3.4 | Yes (`healthcare_facilities`) | 7 distinct `facility_type`s; ODbL attribution |
| `backend/research/green_cover/data/processed/green_cover_ndvi_sample.csv` | Dataset (Green) | 15 seasonal NDVI rows (5×3) | Verified | 3.4 | Yes (`green_cover_observations`) | Fixed-season comparison required |
| `backend/research/green_cover/data/processed/green_cover_locality_summary.csv` | Dataset (Green) | 5 summary rows (NDVI + WorldCover + OSM parks) | Verified | 3.4 | Yes (`green_cover_observations`) | Copernicus + CC-BY-4.0 + ODbL attribution |
| `backend/research/infrastructure/data/processed/transit_stations.csv` | Dataset (Transit) | 38 operational Metro/RRTS stations | Verified | 3.4, 3.5 | Yes (`transit_infrastructure`) | ODbL attribution; operational only |
| `backend/research/infrastructure/data/processed/road_corridors.geojson` | Dataset (Transit) | DME/NE3 & Hindon Elevated corridors | Verified | 3.4, 3.5 | Yes (`transit_infrastructure`) | `EPSG:4326` LineStrings |
| `backend/research/infrastructure/data/raw/official/projects_register.csv` | Dataset (Infra) | 9 projects (`INFRA-01`–`09`) | Verified | 3.4, 3.5 | Yes (`infrastructure_projects`) | `INFRA-08/09` are `Proposed` |
| `backend/research/infrastructure/data/processed/project_locality_impact_sample.csv` | Dataset (Infra) | 45 project-locality impact links | Verified | 3.4, 3.5 | Yes (`project_locality_impact`) | Tracks `eligible_for_current_score` |
| `backend/research/real_estate_prices/data/processed/locality_price_extended.csv` | Dataset (Prices) | 167 quarterly 99acres asking prices | Audited (`33` missing, `9` partial) | 3.4 | **Gated** (`property_price_observations`) | **Do not expose via public API** until licensing cleared |
| `backend/research/real_estate_prices/data/processed/market_benchmark_series.csv` | Dataset (Prices) | 118 NHB RESIDEX (Ghaziabad) + RBI HPI (Delhi) | Verified | 3.4 | Yes (`market_benchmark_observations`) | City-level macro benchmarks only |
| `backend/research/real_estate_prices/data/processed/circle_rate_series.csv` | Dataset (Prices) | Header-only (`0` rows) | Deferred | — | No (for V1) | Scanned Hindi PDFs unextracted |

---

## 5. Key Documentation Files

| File Path | Category | Purpose | Current Status | Phase 3 Task | Notes |
|---|---|---|---|---|---|
| `docs/decisions.md` | Docs | Central ADR/decision record | Up-to-date (`2026-12-06`) | All | Must be respected; update only for accepted decisions |
| `docs/database-design.md` | Docs | Phase 1 conceptual ERD | Superseded in detail by `phase3_architecture.md` | 3.2 | Keep intact as Phase 1 baseline |
| `docs/locality-data-coverage.md` | Docs | 45-cell coverage matrix | Complete (`2026-12-06`) | 3.6 | Minor text note: quotes `1.58 km` vs `1.827 km` for Vasundhara AQI |
| `docs/data-quality-and-source-evaluation.md` | Docs | 8-dimension source & license register | Complete (`2026-12-06`) | 3.3, 3.7 | Authoritative licensing & classification reference |
| `docs/temporal-alignment-check.md` | Docs | Phase 1 temporal template | Template (`Pending`) | 3.3 | Actual ML verdicts live in `price_data_final_audit.md` & `decisions.md` |

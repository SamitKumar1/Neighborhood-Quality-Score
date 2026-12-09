# Phase 3 Implementation Plan — Neighbourhood Quality Score for NCR Homebuyers

**Date:** 2026-12-08  
**Owners:** Developer 1 (Backend, DB, Spatial, API) & Developer 2 (Data Architecture, Ingestion, Quality, ML Metadata)  
**Prerequisite:** Formal sign-off on Task 3.1 deliverables (`phase3_architecture.md`, `phase3_existing_file_inventory.md`, `phase3_dependency_map.md`, `docs/adr/`).

---

## Sequencing & Parallelism Overview

```mermaid
flowchart LR
    T31["Task 3.1<br/>Repository Audit &<br/>Architecture Design"] --> T32["Task 3.2<br/>Database Schema<br/>Design & Migrations"]
    T32 --> T33["Task 3.3<br/>Ingestion Contracts<br/>& Provenance"]
    T33 --> T34["Task 3.4<br/>Data Ingestion<br/>Pipelines"]
    T33 --> T35["Task 3.5<br/>Spatial Processing &<br/>Infra Separation"]
    T34 --> T36["Task 3.6<br/>Data-Access &<br/>Scoring-Support Services"]
    T35 --> T36
    T36 --> T37["Task 3.7<br/>FastAPI Endpoints &<br/>API Documentation"]
    T37 --> T38["Task 3.8<br/>Integration Testing,<br/>Validation & Closure"]
```

- **Sequential critical path:** `3.1 → 3.2 → 3.3 → 3.6 → 3.7 → 3.8`.
- **Parallelizable after Task 3.3:** Task 3.4 (tabular/domain ingestion pipelines) and Task 3.5 (PostGIS spatial distance/buffer verification & operational vs. future infrastructure separation) can proceed in parallel.

---

## Task 3.1 — Repository Audit and Architecture Design

- **Objective:** Inspect the entire existing repository and Phase 2 data assets, document the current vs. target architecture, map datasets to logical entities, and record unresolved technology decisions as ADRs without writing Phase 3 code.
- **Developer 1 Responsibilities:** Audit FastAPI backend, PostgreSQL/PostGIS, Docker, dependencies, scripts, and tests; design target DB/API/migration architecture.
- **Developer 2 Responsibilities:** Audit Phase 2 docs and processed datasets, field/type consistency, geographic integrity, licensing, and ML eligibility metadata.
- **Shared Responsibilities:** Jointly review logical ERD, canonical 5 localities, separation of Current/Future/Real-Estate outputs, and approve Task 3.1 deliverables.
- **Required Inputs:** Existing repo (`backend/`, `database/`, `frontend/`, `docs/`, `docker-compose.yml`, `.env.example`), `docs/decisions.md`, `validated_localities.json`.
- **Exact Work:** Execute full audit and produce the five Task 3.1 deliverables.
- **Expected Output / Files:** `docs/phase3_architecture.md`, `docs/phase3_implementation_plan.md`, `docs/phase3_existing_file_inventory.md`, `docs/phase3_dependency_map.md`, `docs/adr/ADR-001..007.md`.
- **Dependencies:** Phase 1 & Phase 2 completion.
- **Acceptance Criteria:** All 12 datasets mapped, all 5 localities verified, `infrastructure_projects` & `project_locality_impact` designed separately from `transit_infrastructure`, 99acres gate documented.
- **Validation / Tests:** Verification against actual file paths, CSV headers, and `pytest` collection behavior.
- **Risks & Caveats:** Do not start implementation before Developer 1 & 2 sign-off.
- **Definition of Done:** Both developers approve all Task 3.1 documents.

---

## Task 3.2 — Database Schema Design and Migration Foundation

- **Objective:** Implement the physical PostgreSQL + PostGIS schema using SQLAlchemy 2.x, GeoAlchemy2, and Alembic migrations, and unify backend configuration.
- **Developer 1 Responsibilities:** Initialize `alembic/` (`alembic.ini`, `env.py`), unify `config.py` + `connection.py`, add `geoalchemy2`/`shapely`/`pydantic-settings` to `requirements.txt`, author SQLAlchemy models in `backend/app/models/`, create initial Alembic migration with GIST/BTREE indexes and foreign keys.
- **Developer 2 Responsibilities:** Verify column types, nullability (no zero-imputation), enum constraints (`project_status`, `ml_eligibility`, `availability_status`), and natural/composite keys against Phase 2 CSV schemas.
- **Shared Responsibilities:** Review `001_initial_schema` migration against `phase3_architecture.md` ERD and test repeatable `alembic upgrade head` on a fresh PostGIS container.
- **Required Inputs:** `docs/phase3_architecture.md`, `docs/adr/ADR-001..004.md`, `database/init.sql`, `docker-compose.yml`.
- **Exact Work:** Create `backend/pyproject.toml` (`testpaths = ["tests"]`); unify `Settings`; write ORM models for Core, Indicator, Future Infra, and Score Support tables; generate & run Alembic migration.
- **Expected Output / Files:** `backend/pyproject.toml`, `backend/alembic.ini`, `backend/alembic/versions/*`, `backend/app/models/*.py`, updated `backend/app/core/config.py` and `connection.py`.
- **Dependencies:** Task 3.1 sign-off.
- **Acceptance Criteria:** `alembic upgrade head` and `alembic downgrade base` succeed cleanly on `postgis/postgis:16-3.4-alpine`; `infrastructure_projects` and `transit_infrastructure` are distinct tables; `source_datasets` includes ML eligibility & publication gate columns.
- **Validation / Tests:** Schema reflection test verifying all tables, PKs, FKs, SRID `4326` geometry columns, and GIST indexes.
- **Risks & Caveats:** Do not alter `database/init.sql` in ways that break existing volumes without migration support.
- **Definition of Done:** Clean migration applied to local PostGIS DB and verified by automated schema tests.

---

## Task 3.3 — Ingestion Contracts and Provenance Framework

- **Objective:** Build the shared ingestion contract layer (`data_sources`, `source_datasets`, `ingestion_runs`, `data_quality_checks`), Pydantic validation schemas, and idempotent upsert utilities.
- **Developer 1 Responsibilities:** Implement `backend/app/pipelines/base.py` (run lifecycle tracking, SHA-256 file checksums, transaction/rollback handling, structured logging) and `data_quality_checks` persistence.
- **Developer 2 Responsibilities:** Define canonical field-normalization rules (locality slug mapping, date/quarter parsing, `NULL` preservation, unit normalization) and seed metadata for `data_sources` & `source_datasets` (including `ml_eligibility` & `publication_gate`).
- **Shared Responsibilities:** Agree on idempotency strategy (upsert on natural keys) and failure thresholds for `data_quality_checks`.
- **Required Inputs:** Task 3.2 schema, `docs/data-quality-and-source-evaluation.md`, `docs/adr/ADR-005.md`.
- **Exact Work:** Build `IngestionRunner` context manager, Pydantic row-validation contracts per domain, and seed loader for `localities` (`validated_localities.json`), `data_sources`, and `source_datasets`.
- **Expected Output / Files:** `backend/app/pipelines/__init__.py`, `backend/app/pipelines/base.py`, `backend/app/pipelines/seed_metadata.py`, `backend/app/schemas/ingestion.py`.
- **Dependencies:** Task 3.2.
- **Acceptance Criteria:** Re-running metadata seeding is idempotent (`0` duplicate rows); every run creates an `ingestion_runs` record and `data_quality_checks` rows; missing values remain SQL `NULL`.
- **Validation / Tests:** Unit & DB integration tests for `IngestionRunner` success, rollback on validation error, and idempotent re-run.
- **Risks & Caveats:** Never coerce blank/`NA` strings to `0`.
- **Definition of Done:** Canonical 5 localities and all source dataset metadata seeded with passing quality checks.

---

## Task 3.4 — Data Ingestion Pipelines (Phase 2 → PostGIS)

- **Objective:** Implement idempotent ingestion pipelines for all validated Phase 2 processed datasets without modifying raw or Phase 2 processed files.
- **Developer 1 Responsibilities:** Implement CLI/module entrypoints and database loaders for AQI (`historical_24h_consolidated.csv`, `aqi_station_locality_distances.csv`), Schools (`schools.csv`), Healthcare (`healthcare_facilities.csv`), and Transit (`transit_stations.csv`, `road_corridors.geojson`).
- **Developer 2 Responsibilities:** Implement loaders and domain quality checks for Green Cover (`green_cover_ndvi_sample.csv`, `green_cover_locality_summary.csv`), Crime Macro Context (`ghaziabad_crime_by_year.csv`), Real Estate (`locality_price_extended.csv`, `market_benchmark_series.csv`), and Infrastructure Projects (`projects_register.csv`, `project_locality_impact_sample.csv`).
- **Shared Responsibilities:** Verify exact row-count parity between Phase 2 CSVs and PostgreSQL tables, and confirm `99acres` rows are tagged with `publication_gate = 'gated_pending_licensing'`.
- **Required Inputs:** Task 3.3 framework, Phase 2 authoritative processed datasets.
- **Exact Work:** Write domain pipeline modules under `backend/app/pipelines/` reusing logic from `backend/research/*/scripts/` where applicable.
- **Expected Output / Files:** `backend/app/pipelines/ingest_aqi.py`, `ingest_facilities.py`, `ingest_green_cover.py`, `ingest_crime.py`, `ingest_infrastructure.py`, `ingest_real_estate.py`.
- **Dependencies:** Task 3.3 (can run in parallel with Task 3.5).
- **Acceptance Criteria:** Exact parity: `5` localities, `9,722` AQI station-days, `186` schools, `274` healthcare facilities, `1,255` crime rows, `38` transit stations, `9` infrastructure projects, `45` project-locality impacts, `167` asking-price rows, `118` benchmark rows.
- **Validation / Tests:** Automated ingestion parity and null-preservation tests against a test PostGIS DB.
- **Risks & Caveats:** Fix the `NaN` fallback bug observed in `process_facilities.py` (`nearest_facility_name`) in the Phase 3 pipeline without altering Phase 2 files.
- **Definition of Done:** Full end-to-end `ingest_all` populates all tables reproducibly with `0` failed quality checks.

---

## Task 3.5 — Spatial Processing and Infrastructure Separation

- **Objective:** Implement PostGIS-backed spatial queries (geodesic distances, `1/3/5 km` facility buffers) and enforce strict separation between operational `transit_infrastructure` and proposed `infrastructure_projects`.
- **Developer 1 Responsibilities:** Implement PostGIS `ST_Distance(::geography)` and `ST_DWithin(::geography)` query services; verify parity with Phase 2 `geopy.distance.geodesic` outputs (`facility_accessibility_sample.csv`, `locality_transit_accessibility.csv`, `aqi_station_locality_distances.csv`).
- **Developer 2 Responsibilities:** Validate `INFRA-01..07` vs. `INFRA-08..09` lifecycle gating (`actual_operational_date <= reference_date`), verify `Mohan Nagar` `Low` confidence propagation, and validate `1.827 km` vs. `1.58 km` Vasundhara AQI station distance.
- **Shared Responsibilities:** Confirm spatial GIST index usage (`EXPLAIN`) and approve spatial tolerance (`<= 0.01 km` vs. `geopy`).
- **Required Inputs:** Task 3.3, PostGIS `localities`, `education_facilities`, `healthcare_facilities`, `transit_infrastructure`, `infrastructure_projects`, `project_locality_impact`.
- **Exact Work:** Build `backend/app/services/spatial_service.py` and `infrastructure_service.py`.
- **Expected Output / Files:** `backend/app/services/spatial_service.py`, `backend/app/services/infrastructure_service.py`, spatial verification tests.
- **Dependencies:** Task 3.3 (can run in parallel with Task 3.4 once target tables exist).
- **Acceptance Criteria:** PostGIS geodesic counts at `1/3/5 km` match `facility_accessibility_sample.csv` (`60/60` rows); `INFRA-08` and `INFRA-09` are never returned by operational transit queries.
- **Validation / Tests:** Spatial integration tests comparing PostGIS outputs to Phase 2 audit CSVs.
- **Risks & Caveats:** Keep `EPSG:4326` geography casts explicit so `ST_DWithin` uses meters, not degrees.
- **Definition of Done:** Spatial service verified against all Phase 2 geodesic benchmarks.

---

## Task 3.6 — Data-Access and Scoring-Support Services

- **Objective:** Build repository/service-layer abstractions for locality profiles, indicator summaries, AQI eligibility (`>= 3` of `5` pollutants, `PM2.5` or `PM10`), macro crime context, and explicit missingness/disclosure payloads.
- **Developer 1 Responsibilities:** Implement `locality_service.py`, `indicator_service.py`, `aqi_service.py`, and `real_estate_service.py` (enforcing `publication_gate` for `99acres`).
- **Developer 2 Responsibilities:** Verify CPCB 5-pollutant AQI eligibility rules, breakpoint edge-case documentation, missingness disclosure strings, and ODbL/CC-BY-4.0 attribution metadata.
- **Shared Responsibilities:** Review service outputs against `docs/decisions.md` mandatory disclosure rules.
- **Required Inputs:** Tasks 3.4 and 3.5, `docs/decisions.md`, `backend/research/aqi/docs/aqi_methodology_verification.md`.
- **Exact Work:** Implement domain services in `backend/app/services/` and Pydantic v2 response schemas in `backend/app/schemas/`.
- **Expected Output / Files:** `backend/app/services/*.py`, `backend/app/schemas/*.py`.
- **Dependencies:** Tasks 3.4 and 3.5.
- **Acceptance Criteria:** Water and Power return explicit `unavailable` status (never `0`); Crime returns `macro_context_only`; `99acres` data is blocked from public service methods; Mohan Nagar carries `Low` confidence warning.
- **Validation / Tests:** Unit and service integration tests covering missingness, AQI 5-pollutant rule, and 99acres gate.
- **Risks & Caveats:** Do not implement final composite scoring weights unless formally approved in `decisions.md`.
- **Definition of Done:** All domain services return verified, disclosure-complete Pydantic models.

---

## Task 3.7 — FastAPI Endpoints and API Documentation

- **Objective:** Expose versioned `/api/v1` REST endpoints for localities, indicators, spatial GeoJSON layers, infrastructure projects, macro crime context, and licensed market benchmarks, plus DB-aware `/api/v1/health`.
- **Developer 1 Responsibilities:** Implement routers under `backend/app/api/`, dependency injection (`get_db`), structured error handlers, and OpenAPI schema metadata.
- **Developer 2 Responsibilities:** Validate API JSON/GeoJSON payloads against Phase 2 data, verify mandatory UI/API disclosure fields, and confirm `99acres` is not exposed publicly.
- **Shared Responsibilities:** Review OpenAPI docs (`/docs`), CORS settings, and frontend `api.ts` contract compatibility.
- **Required Inputs:** Task 3.6 services, `docs/adr/ADR-006.md`.
- **Exact Work:** Create routers (`localities.py`, `indicators.py`, `infrastructure.py`, `context.py`), update `health.py` (optional DB check), and mount in `main.py`.
- **Expected Output / Files:** `backend/app/api/*.py`, updated `backend/app/main.py`.
- **Dependencies:** Task 3.6 (and licensing clearance check before exposing any `99acres` endpoint).
- **Acceptance Criteria:** All endpoints return `200` with valid Pydantic envelopes, `coverage`, `confidence`, and `disclosures`; `/api/v1/localities/{id}/geojson` returns valid `EPSG:4326` GeoJSON.
- **Validation / Tests:** FastAPI `TestClient` API tests for all endpoints, `404` handling, and `99acres` gate enforcement.
- **Risks & Caveats:** `99acres` licensing remains a hard gate for locality price endpoints.
- **Definition of Done:** Complete `/api/v1` surface documented in OpenAPI and passing API tests.

---

## Task 3.8 — Integration Testing, Data Validation, and Phase 3 Closure

- **Objective:** Execute full end-to-end integration tests (ingestion → PostGIS → FastAPI), verify all Phase 3 acceptance criteria, and produce Phase 3 closure documentation.
- **Developer 1 Responsibilities:** Run full `pytest` suite (unit, DB, spatial, API), verify Docker Compose reproducibility from a clean volume, and check `frontend` build compatibility.
- **Developer 2 Responsibilities:** Run end-to-end data integrity and disclosure audit across all 5 localities and verify no Phase 2 files were altered.
- **Shared Responsibilities:** Sign off Phase 3 completion and update `docs/decisions.md` for any newly resolved decisions.
- **Required Inputs:** Tasks 3.2–3.7.
- **Exact Work:** Run CI/local verification suite, validate clean-slate DB setup + ingestion + API responses, and write Phase 3 closure summary.
- **Expected Output / Files:** `backend/tests/test_integration_*.py`, Phase 3 closure report in `docs/`.
- **Dependencies:** Task 3.7.
- **Acceptance Criteria:** `100%` of `backend/tests/` pass against clean PostGIS container; `0` zero-imputation violations; `0` unlicensed `99acres` exposure.
- **Validation / Tests:** Full `pytest` run + clean `docker compose down -v && up -d db && alembic upgrade head && ingest_all`.
- **Risks & Caveats:** Ensure `research/aqi/archive/` is excluded from `pytest` discovery.
- **Definition of Done:** Phase 3 signed off by both developers; ready for Phase 4 (Frontend MapLibre integration & Scoring/ML).

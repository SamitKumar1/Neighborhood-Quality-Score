# Phase 7 — Task 7.1: Production Architecture Audit & Release Readiness

**Document ID:** `docs/phase7_release_readiness.md`  
**Date:** `2026-12-11`  
**Scope:** Limited Controlled Pilot — 5 Canonical Ghaziabad Localities (`Vasundhara`, `Vaishali`, `Indirapuram`, `Pratap Vihar`, `Mohan Nagar`)  
**Target Release:** Limited controlled usability & comprehension pilot (not a commercial launch or NCR-wide service)

---

## 1. Executive Summary & Gate 1 Status

This document records the **Task 7.1 Production Architecture Audit and Release Readiness** review of the Neighbourhood Quality Score platform across backend, database, geospatial/ingestion pipelines, Phase 5 scoring, Phase 6 market/publication controls, and the React + TypeScript frontend.

### Gate 1 — Release Readiness Verdict: **CONDITIONAL / HOLD FOR BLOCKER REMEDIATION**
The core architecture, Phase 5 scoring engine (`v0.1-frozen`), and Phase 6 Track A / Track B publication controls are **sound and verified**, and no `99acres` or deferred ML data leaks through public APIs. However, **two Release Blockers** must be resolved before any public/pilot deployment proceeds (per Release Principles 4 and 6):
1. **BLK-01 (Release Principle 4):** No runtime database-backed suppression override exists to suppress a locality's score or individual indicator *without a redeployment* (current scoring recomputes live from `config/scoring_spec_v0_1.json` and observation tables).
2. **BLK-02 (Reproducibility & Dependency Integrity):** `backend/requirements.txt` contains unpinned package names and omits runtime dependencies (`pandas`, `numpy`, `requests`, `geopy`) used by ingestion/scoring modules, and no production container/process definitions (`Dockerfile` for backend/frontend) or DB-backed readiness check (`/health` does not verify PostgreSQL connectivity) are yet in place.

*(Note: Once `BLK-01` and `BLK-02` are resolved in Tasks 7.2–7.4, Gate 1 transitions to **PASS**.)*

---

## 2. Architecture & Dependency Inventory (Part A)

### 2.1 System Components

| Layer | Technology & Entrypoints | Key Responsibilities | Audit Status |
|---|---|---|---|
| **Backend API** | FastAPI (`0.165.0`), Uvicorn, Pydantic (`2.14.4`) — `backend/app/main.py`, `backend/app/api/v1/router.py` | REST endpoints (`/api/v1/*`), CORS middleware, sanitized error handlers (`backend/app/core/errors.py`) | Verified (hardening needed for CORS/OpenAPI in prod) |
| **Database & Spatial** | PostgreSQL 16 + PostGIS 3.4 (`postgis/postgis:16-3.4-alpine` in `docker-compose.yml`), SQLAlchemy (`2.1.9`), GeoAlchemy2 (`0.21.0`), Shapely (`2.2.0`) | Canonical localities (`localities`), provenance (`data_sources`, `source_datasets`), observations, `score_snapshots`, `public_property_price_observations` view | Verified (`b1bee717a8fe` at head) |
| **Migrations** | Alembic (`1.20.1`) — `backend/alembic/versions/` (`5` revisions: `c027bfa21d6e` → `b1bee717a8fe`) | Schema creation, locality seeding, `public_property_price_observations` view, Phase 5 `score_snapshots` & Phase 6 ML eligibility metadata | Verified |
| **Ingestion & Geospatial** | Python CLI (`backend/app/ingestion/cli.py`, `backend/app/geospatial/cli.py`) | Validated ETL from `data_contracts/` and `backend/research/`, spatial association, provenance logging | Verified |
| **Phase 5 Scoring** | `backend/app/scoring/` (`engine.py`, `aggregator.py`, `validators.py`, `future_infrastructure.py`, `sensitivity.py`), `config/scoring_spec_v0_1.json` | Current Quality (`v0.1-frozen`), `N=500` Monte Carlo jitter, `14+3` sensitivity scenarios, categorical Future Infrastructure gate | Verified (`0.0000` golden-value match) |
| **Phase 6 Controls** | `backend/app/services/publication_policy.py`, `backend/app/api/v1/real_estate.py`, `config/phase6_data_readiness_v1.json` | Enforces Track A (city-level NHB RESIDEX & RBI HPI + milestones) vs Track B (internal `99acres` & deferred ML) | Verified |
| **Frontend SPA** | React (`19.3.1`), TypeScript (`~6.0.3`), Vite (`8.4.0`), React Router (`7.18.7`), Tailwind CSS (`4.3.5`) | Lazy-loaded routes (`AppRouter.tsx`), `apiClient` with 60s in-memory GET cache (`frontend/src/services/api.ts`) | Verified (`tsc -b && vite build` & `eslint .` clean) |
| **Mapping & Charts** | `maplibre-gl` (`6.21.0`), `plotly.js-dist-min` (`4.3.1`) | Interactive locality/facility layers (`InteractiveMap.tsx`, `ComparisonMap.tsx`), Plotly explainability & trend charts (`PlotlyChart.tsx`) | Verified (tile URL hardcoded; large Plotly chunk) |

### 2.2 End-to-End Representative Dataset Traces

1. **Air Quality (`IND-AQI-01`, `cpcb_historical_24h_v1`):**
   - **Path:** `backend/research/aqi/processed/` → `backend/app/ingestion/pipelines/` → `aqi_observations` + `aqi_stations` + `locality_aqi_associations` → `IndicatorRepository` / `input_retriever.py` → `CurrentQualityScoringEngine` / `IndicatorService.get_aqi` → `GET /api/v1/localities/{id}/aqi` & `GET /api/v1/scores/current-quality/{id}` → `LocalityProfilePage` & `MapExplorerPage`.
   - **Verified Attributes:** Retains station-level `geographic_resolution`, `distance_km` (e.g., `5.055 km` for Pratap Vihar), `observation_period` (`2025-12-01` to `2026-11-30`), `µg/m³` / AQI units, seasonal coverage (`DJF/MAM/JJAS/ON`), `confidence_tier`, and station-proxy limitations.
2. **Green Cover (`IND-GRN-01`, `sentinel2_ndvi_v1`):**
   - **Path:** Sentinel-2 NDVI processed data → ingestion & validation (`min_valid_pixel_pct >= 85%`, `max_cloud_pct <= 15%`) → `green_cover_observations` → `input_retriever.py` → `GET /api/v1/localities/{id}/green-cover` & scoring → frontend `LocalityProfilePage`.
   - **Verified Attributes:** Retains post-monsoon observation window (`latest_post_monsoon`), `ndvi` unit, `baseline >= 4.0`, and locality buffer resolution.
3. **Property Prices & Benchmarks (`99acres_asking_prices_v1` vs `nhb_residex_ghaziabad_v1` / `rbi_hpi_delhi_v1`):**
   - **Path:** Raw research CSVs → `property_prices` / `market_benchmarks` tables (`publication_eligibility` column on `source_datasets` & `property_price_observations`) → `PublicationPolicy` & `public_property_price_observations` SQL view → `GET /api/v1/localities/{id}/property-prices` & `GET /api/v1/real-estate/market-benchmarks` → `RealEstatePage`.
   - **Verified Attributes:** `99acres_asking_prices_v1` (`gated_pending_licensing`) is **blocked at the service and SQL view boundary** (`locality_asking_prices_exposed: false`). Only city-level NHB RESIDEX (Ghaziabad) and RBI HPI (Delhi) are returned with `geographic_warning` disclosures.
4. **Water & Power (Unavailable Domains):**
   - **Path:** `config/scoring_spec_v0_1.json` (`excluded_unavailable_domains`) → `CurrentQualityScoringEngine` (`validation_status="unavailable"`, `effective_weight=0.0`, `water_and_power_denominator_weight=0.0`) → `GET /api/v1/scores/current-quality/{id}` → UI disclosure banner.
   - **Verified Attributes:** Never zero-imputed; explicitly excluded from denominator with mandatory scope disclosure.

---

## 3. Environment & Configuration Audit (Part B)

| Area | Current State | Production Risk / Gap |
|---|---|---|
| **Environment Variables** | `.env.example` defines `APP_ENV`, `API_PORT`, `FRONTEND_ORIGIN`, `POSTGRES_*`, `DATABASE_URL`, `AQI_API_*`. `frontend/.env.example` defines `VITE_API_BASE_URL`. | `backend/app/core/config.py` defaults `POSTGRES_PASSWORD=""` and `APP_ENV="development"` without fail-fast validation when `APP_ENV=production`. |
| **CORS & HTTP Methods** | `main.py` uses `allow_origins=settings.frontend_origin`, `allow_credentials=True`, `allow_methods=["*"]`, `allow_headers=["*"]`. | Overly broad for a public read-only API; should restrict to `GET, HEAD, OPTIONS` and `allow_credentials=False`. |
| **API Docs / Debug** | FastAPI `docs_url`, `redoc_url`, `openapi_url` are always enabled. | Acceptable for pilot or should be toggleable via `APP_ENV` / `ENABLE_API_DOCS`. |
| **DB Connection & Pooling** | `connection.py` creates engine with `pool_pre_ping=True` only. | Missing explicit `pool_size`, `max_overflow`, `pool_recycle`, and `statement_timeout` for production resilience. |
| **Health Check** | `GET /api/v1/health` returns static `{"status": "healthy"}`. | Does not invoke `check_database_connection()`; load balancers cannot detect DB outages. |
| **Map Tile Dependencies** | `InteractiveMap.tsx` & `ComparisonMap.tsx` hardcode `https://tile.openstreetmap.org/{z}/{x}/{y}.png`. | Violates OSM Tile Usage Policy under hosted pilot load; not configurable via `VITE_MAP_TILE_URL`, no tile-error fallback. |
| **Backend Dependencies** | `backend/requirements.txt` has 12 unpinned packages (`fastapi`, `uvicorn`, etc.) and omits `pandas`, `numpy`, `requests`, `geopy`. | Non-reproducible builds; cannot run `pip install -r requirements.txt` cleanly for ingestion/scoring. |
| **Frontend Dependencies** | `frontend/package-lock.json` present; `npm audit --omit=dev` reports **0 vulnerabilities**. `vendor-plotly` is `4.64 MB` (`1.43 MB` gzip). | Clean security posture; large Plotly chunk acceptable for pilot (lazy-loaded per route). |
| **Migrations & Seed Data** | `alembic current` is `b1bee717a8fe (head)`; 5 localities seeded via migration `b4ff263e0a3e`. | Ingestion & scoring require CLI runs post-migration; needs documented/automated seed & restore verification (Task 7.3/7.4). |

---

## 4. Release Issue Register (Part C)

| ID | Severity | Affected Component | Evidence | Required Action | Status |
|---|---|---|---|---|---|
| **BLK-01** | **Blocker** | `backend/app/scoring/engine.py`, `ScoringService`, DB schema | Release Principle 4 requires suppressing a locality's score or individual indicator *without redeployment*. Currently `ScoringService` recomputes live from `config/scoring_spec_v0_1.json` with no DB-level runtime suppression override. | Add a DB-backed `publication_overrides` (or locality/indicator suppression flag) checked by `ScoringService` / `IndicatorService` at request time, manageable via admin/ops CLI without redeploying code. | **Open** (Target: Task 7.2/7.5) |
| **BLK-02** | **Blocker** | `backend/requirements.txt`, `backend/app/api/health.py`, deployment config | `requirements.txt` is unpinned and missing `pandas`/`numpy`/`requests`/`geopy`; `/api/v1/health` does not verify DB connectivity; no production `Dockerfile` / backup-restore verification yet. | Pin all backend dependencies (`pip freeze` / lockfile), wire DB readiness check into `/api/v1/health` (or `/ready`), and complete production container + backup/restore verification. | **Open** (Target: Task 7.2/7.3) |
| **MAJ-01** | **Major** | `frontend/src/components/map/InteractiveMap.tsx`, `ComparisonMap.tsx` | Hardcoded `https://tile.openstreetmap.org/{z}/{x}/{y}.png` without env var (`VITE_MAP_TILE_URL`) or error fallback. | Parameterize tile URL via `VITE_MAP_TILE_URL` with a compliant tile provider for hosted pilot and add tile-load error handling. | **Open** (Target: Task 7.2/7.4) |
| **MAJ-02** | **Major** | `backend/app/core/config.py`, `backend/app/main.py`, `backend/app/database/connection.py` | Empty `POSTGRES_PASSWORD` default allowed when `APP_ENV=production`; wildcard CORS `allow_methods=["*"]` + `allow_credentials=True`; no DB `pool_size`/`pool_recycle`/`statement_timeout`. | Enforce non-empty secrets and non-localhost `FRONTEND_ORIGIN` in production mode; restrict CORS to `GET, HEAD, OPTIONS` with `allow_credentials=False`; configure SQLAlchemy pool & statement timeout. | **Open** (Target: Task 7.2) |
| **MIN-01** | **Minor** | `backend/app/api/v1/real_estate.py` (`get_locality_infrastructure_milestones`) | SQL query joins `source_datasets` without filtering `sd.publication_eligibility IN ('public', 'public_with_attribution')`. | Add `PublicationPolicy` / `publication_eligibility` filter to the milestones query for defense-in-depth. | **Open** (Target: Task 7.2) |
| **MIN-02** | **Minor** | `backend/app/services/scoring_service.py` | `_sensitivity_cache` and `_geo_uncertainty_cache` are process-local class attributes with no invalidation hook. | Add cache invalidation or TTL if underlying observations/overrides change at runtime. | **Open** (Target: Task 7.5) |
| **MIN-03** | **Minor** | `frontend/vite.config.ts` (`vendor-plotly`) | `vendor-plotly-DSok_OVK.js` is `4,636.89 kB` (`1,425.11 kB` gzipped), triggering Vite chunk size warning (`>1200 kB`). | Monitor LCP/load times during Task 7.4 performance audit; consider partial Plotly bundle if needed. | **Open** (Target: Task 7.4) |

---

## 5. Phase 5 & Phase 6 Behaviour Confirmation (Part D)

1. **Current Quality Score Suppression & Methodology Versioning:** Confirmed in `backend/app/scoring/aggregator.py` (`evaluate_suppression` sets `SCORE_SUPPRESSED`, `SCORE_AVAILABLE_WITH_LIMITATIONS`, or `SCORE_AVAILABLE`) and `backend/app/models/scoring.py` (`score_snapshots` stores `methodology_version = 'v0.1-frozen'` with unique constraint on `(locality_id, score_domain, scoring_date, methodology_version)`).
2. **Future Infrastructure Assessment Separation:** Confirmed in `backend/app/scoring/future_infrastructure.py` and `GET /api/v1/scores/future-infrastructure/{locality_id}` (`numerical_score: null`, `numerical_score_suppressed: true`, `assessment_type: "categorical"`). Completely decoupled from Current Quality Score.
3. **Missingness Policy:** Confirmed `zero_imputation_prohibited: true` in `config/scoring_spec_v0_1.json` and `engine.py`; missing indicators (`Water`, `Power`) remain `unavailable` with `effective_weight = 0.0`.
4. **Sensitivity & Geographic Uncertainty:** Confirmed `14+3` sensitivity scenarios (`GET /api/v1/scores/sensitivity`) and `N=500` WGS84 Monte Carlo jitter (`GET /api/v1/scores/geographic-uncertainty`, e.g., Mohan Nagar `[48.04–55.50]`) are exposed with plain-language explanations.
5. **Phase 6 Publication Track & Non-Exposure:** Confirmed **Track A (Public Product) + Track B (Internal Research)** via `GET /api/v1/real-estate/methodology` and `PublicationPolicy`. `99acres_asking_prices_v1` (`gated_pending_licensing`) and deferred ML outputs (`gate4_status: DEFERRED_FAILED_THRESHOLDS`) are **never exposed** in any public API response or frontend bundle.

---

## 6. Initial Deployment Requirements

Before Gate 1 can pass and any limited pilot deployment is permitted:
1. Resolve **BLK-01** (runtime DB-backed suppression override without redeployment) and **BLK-02** (pinned `requirements.txt`, DB-aware `/health` check, production container/startup config).
2. Resolve **MAJ-01** (configurable, policy-compliant map tile URL) and **MAJ-02** (production config validation, CORS hardening, DB pool & timeout settings).
3. Maintain strict **Track A** boundary (no `99acres` raw/derived data, no ML growth outlook, no combined score, no investment recommendations).
4. Execute **Tasks 7.2–7.6** (security/backup hardening, E2E/accessibility/performance verification, operational runbook, homebuyer usability pilot, reproducible local demo).

---

## 7. Automated Verification Baseline (Observed `2026-12-11`)

- **Backend Test Suite (`cd backend && ./venv/bin/pytest -q`):** **`62 passed, 5 warnings in 97.74s`**
- **Frontend Production Build (`cd frontend && npm run build`):** **`✓ built in 1.01s`** (`tsc -b && vite build`)
- **Frontend Linter (`cd frontend && npm run lint`):** **`0 errors, 0 warnings`** (`eslint .`)
- **Frontend Dependency Audit (`cd frontend && npm audit --omit=dev`):** **`found 0 vulnerabilities`**
- **Alembic Migration State (`cd backend && ./venv/bin/alembic current`):** **`b1bee717a8fe (head)`**


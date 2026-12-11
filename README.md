# Neighbourhood Quality Score (Ghaziabad V1 Pilot)

An evidence-backed, transparent neighbourhood intelligence platform for prospective NCR homebuyers, built with **FastAPI**, **PostgreSQL 16 + PostGIS 3.4**, and **React + TypeScript + MapLibre GL + Plotly.js**.

---

## 1. Project Overview, Problem & Intended Users

- **Problem Statement:** Prospective NCR homebuyers rely on fragmented marketing claims, unverified portal listings, and opaque "overall scores" that conflate air quality, transit proximity, future infrastructure speculation, and property prices.
- **Intended Users:** Prospective homebuyers researching neighbourhoods in Ghaziabad who want transparent, source-attributed evidence with explicit uncertainty and missingness disclosures.
- **Actual Release Classification:** **`Internal Demonstration`** (technical, security, publication-boundary, golden-regression, and backup/restore gates pass; external `8–12` participant usability pilot sessions, independent cold-start reproduction, and legal review of Terms remain pending before `Limited Controlled Pilot` / `Public Beta`).

## 2. Supported Localities & Key Working Capabilities

- **Supported Pilot Localities (`5`):** `Vasundhara`, `Vaishali`, `Indirapuram`, `Pratap Vihar`, `Mohan Nagar`. *(Demonstration scope only — not representative of Delhi NCR.)*
- **Key Working Capabilities:**
  - **Current Neighbourhood Quality Score (`v0.1-frozen`):** Evaluates `5` domains (`AQI 0.25`, `Operational Transit 0.25`, `Healthcare 0.20`, `Education 0.15`, `Green Environment 0.15`) with `S0–S4` sensitivity ranges and `N=500` Monte Carlo geographic uncertainty. `Water` and `Power` remain explicitly `SOURCE_UNAVAILABLE` (never zero-imputed).
  - **Future Infrastructure Assessment:** Separate categorical evidence summary (`INFRA-08`/`09` lack DPR geometry; numerical score suppressed).
  - **Fair Side-by-Side Comparison:** Common-indicator default across 2–5 localities with per-locality coverage (`availCount/11`) and `coordinate_confidence`; never declares a winner.
  - **Track A Real-Estate Context:** City-level `NHB RESIDEX` (Ghaziabad) and `RBI HPI` (Delhi) benchmarks only; `99acres` asking prices and deferred ML models remain strictly gated (Track B).
  - **Operational & Governance Controls:** Runtime kill switch (`publication_overrides` without redeployment), `/sources` (licences & attribution), `/terms` & `/privacy`, `/changelog`, and anonymous `/report-issue`.

## 3. Screenshots & Demonstration Status

- *Desktop screenshots and the 4–6 minute real-app walkthrough recording are pending human desktop capture.*
- **Static / Read-Only Fallback Archive:** Available immediately without a database at [`static_fallback/index.html`](static_fallback/index.html) (`static_fallback/public_snapshot.json`).
- **Live Demo Status:** Not currently hosted on a public URL (`Internal Demonstration`); reproducible locally via Docker + `demo_local.sh`. If a live URL is later published and expires after the 3-month pilot, this section will direct users to the tagged archive and `static_fallback/index.html`.

## 4. Architecture & Technology Stack

See [docs/architecture.md](docs/architecture.md) for the full system diagram and trade-offs.
- **Backend:** Python 3.13, FastAPI, Pydantic v2, SQLAlchemy 2, GeoAlchemy2, Shapely, Alembic (`17` pinned packages in `backend/requirements.txt`).
- **Database:** PostgreSQL 16 + PostGIS 3.4 (`postgis/postgis:16-3.4-alpine`).
- **Frontend:** React 19, TypeScript, Vite 8, Tailwind CSS 4, MapLibre GL JS, Plotly.js.

## 5. Data Sources, Licensing & Methodology

- **Code Licence:** [MIT License](LICENSE) (applies to original source code only; does not grant rights to third-party data).
- **Data Sources (`16` public, `2` restricted):** Auto-inventoried in [docs/generated/phase9_evidence_inventory.md](docs/generated/phase9_evidence_inventory.md). Includes OpenStreetMap (`ODbL 1.0`), Copernicus Sentinel-2, CPCB/UPPCB (`GODL-India`), NCRB/UP Police (`context_only`), NHB RESIDEX, RBI HPI, and NCRTC/DMRC official milestones. See [docs/phase9_licence_and_attribution_audit.md](docs/phase9_licence_and_attribution_audit.md).
- **Methodology:** [docs/phase5_methodology.md](docs/phase5_methodology.md) (`v0.1-frozen`).

## 6. Installation, Local Execution & Testing

1. Copy `.env.example` to `.env` and `frontend/.env.example` to `frontend/.env`, setting a local `POSTGRES_PASSWORD`.
2. Start PostGIS, run migrations, and execute pre-publication quality checks:
   ```bash
   ./scripts/demo_local.sh
   ```
3. Start the FastAPI backend:
   ```bash
   cd backend && ./venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000
   ```
4. Start the React frontend:
   ```bash
   cd frontend && npm run dev
   ```
5. Open `http://localhost:5173`.

### Verification Commands
```bash
# Backend RC suite (golden regression, security, publication boundary, kill switch, E2E)
cd backend && ./venv/bin/pytest \
  tests/test_phase8_golden_regression_and_anchors.py \
  tests/test_phase7_security_and_publication_boundary.py \
  tests/test_phase7_ops_and_kill_switch.py \
  tests/test_phase7_e2e_and_failure_states.py \
  tests/test_phase6_publication_controls.py \
  tests/test_health.py -q

# Frontend type-check, production build, and lint
cd frontend && npm run build && npm run lint
```

## 7. Known Limitations & Future Work

- **Canonical Limitations:** See [docs/known_limitations.md](docs/known_limitations.md) (5-locality scope, `Mohan Nagar` `low`-confidence proxy, `Pratap Vihar` `5.055 km` AQI station, district-only crime, `Water`/`Power` `SOURCE_UNAVAILABLE`, `INFRA-08`/`09` suppressed, `99acres` gated, `INFRA-04` backtest negative/inconclusive, ML deferred).
- **Future Work:** Execute external `8–12` participant usability pilot & independent cold-start reproduction, complete field second-source verification of OSM facilities, obtain legal review of Terms & Disclaimer, and evaluate utility-level water/power telemetry.

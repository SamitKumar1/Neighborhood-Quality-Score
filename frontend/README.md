# NeighbourhoodIQ Frontend

React 19 + TypeScript 6 + Vite 8 (Rolldown) + Tailwind CSS 4 + Plotly + MapLibre GL JS frontend for the **Neighbourhood Quality Score for NCR Homebuyers** platform.

## Features Implemented (Phase 4)
- **Locality Discovery & Profiles (`/`, `/locality/:id`)**: Search and explore the 5 canonical Ghaziabad pilot localities (`vasundhara`, `vaishali`, `indirapuram`, `pratap-vihar`, `mohan-nagar`) with Mohan Nagar's low-confidence station proxy (`node:6397652318`) explicitly disclosed.
- **Interactive Map (`/map`)**: MapLibre GL JS explorer with 10 switchable layers, clustering for dense OSM facilities, backend geodesic distances, and distinct dashed overlays for unverified DPR future proposals.
- **Evidence Dashboards**: Dedicated domain modules for AQI (5 approved 24H pollutants via Plotly), Education (school buffers separate from colleges/universities), Healthcare (hospitals and clinics strictly separate), Green Cover (Sentinel-2 NDVI separate from OSM green spaces), Operational Transit (`INFRA-01..07`), Macro Crime Context, and explicit V1 Unavailable Placeholders for Water Availability and Power Reliability.
- **Future Infrastructure (`/future-infrastructure`)**: Verified project lifecycle tracking (`infrastructure_projects` + `project_locality_impact`) strictly excluded from Current Quality Score and operational transit.
- **Real Estate Market Intelligence (`/real-estate`)**: Publication-gated interface withholding `99acres` (`SOURCE_NOT_CLEARED`) while plotting eligible NHB RESIDEX Ghaziabad (`2017-18=100`) and RBI HPI Delhi (`2010-11=100`) series on separate historical Plotly charts.
- **Locality Comparison (`/compare`)**: Side-by-side 2-to-5 locality comparison matrix, single-unit Plotly charts, comparability safeguards, geographic comparison map, and zero automatic composite winner.
- **Explainability, Methodology & Printable Reports (`/methodology`, `/sources`, `/report/:id`)**: Backend-grounded confidence taxonomy, full methodology guide, public source registry, and 15-section Print/PDF locality dossiers.

## Environment Configuration

Copy `.env.example` to `frontend/.env` if overriding the default local API target:

```bash
cp frontend/.env.example frontend/.env
# VITE_API_BASE_URL=http://127.0.0.1:8000/api/v1
```

If omitted, `frontend/src/services/api.ts` defaults to `http://127.0.0.1:8000/api/v1`. Never place secrets in `VITE_*` variables.

## Local Development

```bash
# Terminal 1: Start PostgreSQL/PostGIS & FastAPI backend
cd backend
./venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000

# Terminal 2: Start React/Vite frontend
cd frontend
npm install
npm run dev
```

## Production Build, Code Splitting & Lint Verification

Route modules load lazily via `React.lazy()`, and `vite.config.ts` separates `vendor-react`, `vendor-maplibre`, and `vendor-plotly` bundles:

```bash
cd frontend
npm run build   # runs tsc -b && vite build
npm run lint    # runs eslint .
```

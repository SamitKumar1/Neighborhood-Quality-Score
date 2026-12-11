# System Architecture — Neighbourhood Quality Score

**Document ID:** `docs/architecture.md`  
**Date:** `2026-12-11`  
**Release Baseline:** `v0.1-frozen` (`Internal Demonstration`)

---

## 1. High-Level Architecture

```mermaid
flowchart TB
  subgraph Ingestion["Ingestion & Geospatial Pipelines"]
    Raw["Raw Sources (CPCB, Sentinel-2, OSM, NCRB, NHB/RBI, Official Infra)"]
    Ingest["backend/app/ingestion & backend/app/geospatial"]
    Raw --> Ingest
  end

  subgraph DB["PostgreSQL 16 + PostGIS 3.4"]
    Registry["Core Registry (localities, data_sources, source_datasets)"]
    Obs["Indicator & Infra Tables + public_property_price_observations View"]
    Snaps["score_snapshots (v0.1-frozen) & score_components"]
    Ops["Phase 7 Ops Tables (publication_overrides, data_changelog_entries, data_issue_reports)"]
    Ingest --> Registry
    Ingest --> Obs
  end

  subgraph Backend["FastAPI Backend (/api/v1/*)"]
    Policy["PublicationPolicy + Runtime Kill Switch"]
    Scoring["Phase 5 Scoring Engine + ScoringService Cache"]
    API["FastAPI Routers + Security Middleware (CORS, Rate Limit, 413, Headers)"]
    Registry --> Policy
    Obs --> Policy
    Ops --> Policy
    Policy --> Scoring
    Scoring --> API
    Snaps --> API
  end

  subgraph Frontend["React 19 + TypeScript SPA"]
    UI["Pages (Dashboard, Profile, Map, Compare, Real Estate, Sources, Terms, Issue)"]
    Map["MapLibre GL JS (VITE_MAP_TILE_URL + In-Map Attribution)"]
    Charts["Plotly.js (role='img', null-preserving missingness)"]
    API --> UI
    UI --> Map
    UI --> Charts
  end
```

---

## 2. Major Technical Choices & Trade-Offs

1. **Backend-Enforced Publication Boundary (`PublicationPolicy` + SQL View):**
   - *Choice:* Enforce `source_datasets.publication_eligibility` and `publication_overrides` at the repository/service layer and via `public_property_price_observations`, rather than hiding restricted `99acres` or `internal_only` data in the React UI.
   - *Trade-off:* Slightly more query boilerplate, but guarantees frontend visibility changes cannot bypass Track A/B separation.
2. **Hybrid Caching + Live Kill Switch (`ScoringService` + `publication_overrides`):**
   - *Choice:* Cache heavy analytical computations (`_score_cache`, `_sensitivity_cache`, `_geo_uncertainty_cache`) in memory (`warm p95 = 4.2 ms`), while checking PostgreSQL `publication_overrides` on every request.
   - *Trade-off:* Process-local cache requires `ScoringService.clear_caches()` on CLI override changes (no Redis needed for a 5-locality pilot).
3. **Single-Node Docker Compose Deployment (`docker-compose.prod.yml`):**
   - *Choice:* PostGIS 16 + FastAPI/Uvicorn + Nginx static frontend on a low-cost VPS (`~$4.50–$6.00/month`) instead of Kubernetes or sleeping free tiers.
   - *Trade-off:* Single-node SPOF mitigated by tested `pg_dump`/`pg_restore` backups and a zero-DB `static_fallback/` archive.
4. **Decoupled Assessments:**
   - Current Quality Score (`v0.1-frozen`), Future Infrastructure Assessment (categorical, numeric suppressed), and Real Estate Context (Track A city indices only; ML deferred) remain strictly separated in DB schemas, API routes, and UI tabs.

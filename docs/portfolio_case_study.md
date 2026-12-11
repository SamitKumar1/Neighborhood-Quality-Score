# Technical Portfolio Case Study — Neighbourhood Quality Score

**Document ID:** `docs/portfolio_case_study.md`  
**Date:** `2026-12-11`  
**Classification:** `Internal Demonstration` (All claims verified in `docs/phase9_claims_evidence_register.md`)

---

## 1. Problem, Motivation & Product Architecture
Homebuyers in Delhi NCR face asymmetric information: property portals highlight asking prices and promised metro corridors without disclosing AQI station distances, coordinate uncertainty, or missing civic data. We built a full-stack spatial decision-support platform (**FastAPI + PostgreSQL 16/PostGIS 3.4 + React 19/TypeScript + MapLibre GL + Plotly.js**) scoped honestly to **5 Ghaziabad pilot localities** (`Vasundhara`, `Vaishali`, `Indirapuram`, `Pratap Vihar`, `Mohan Nagar`).

## 2. Engineering, Data & Geospatial Challenges
- **Publication-Boundary Enforcement:** `99acres_asking_prices_v1` (`167` rows) lacked redistribution clearance. Rather than hiding it in the frontend, we enforced `PublicationPolicy` at the SQL view (`public_property_price_observations = 0` rows), repository, and API layers, verified by automated sentinel-fixture tests across all `28` public `/api/v1/*` routes.
- **Runtime Kill Switch Without Redeployment:** Implemented `publication_overrides` + `ops_cli.py` + `ScoringService.clear_caches()` so any locality score, indicator, or dataset can be suppressed immediately without code redeployment, while maintaining `warm p95 = 4.2 ms` on `/scores/current-quality/vasundhara`.
- **Spatial & Proxy Uncertainty:** Without municipal ward polygons, `Mohan Nagar` relies on a `low`-confidence metro proxy; we quantified this via `N=500` WGS84 Monte Carlo jitter (`[48.04–55.50]`) rather than hiding uncertainty behind a single point score.
- **Comparison Fairness:** `ComparisonMatrixTable.tsx` defaults to showing only the common indicator set across selected localities, displays per-locality coverage (`availCount/11`), and never declares an overall winner.

## 3. Research Findings & Major Trade-Offs
- **Honest Negative / Deferred Results:** Our pre-registered `INFRA-04` RRTS backtest returned **negative / inconclusive** causal evidence (`+7.464 pp` spurious `2022-Q4` placebo DID), and our ML growth-outlook pipeline **formally deferred** at Gate 4 (`15` non-overlapping `4Q` windows vs `50` required; XGBoost not attempted). Refusing to publish an overfit model or fabricated `Water`/`Power` scores preserved scientific integrity.
- **Depth Over Breadth (Phase 8):** With a two-developer maintenance budget (`~114 hrs/year` for `5` localities), we froze the capacity cap at `5` localities (`0` expansion) and prioritized `v0.1-frozen` golden-regression (`2/2` byte-identical) and `seed=42` facility auditing.

## 4. Pilot Outcomes, Limitations & Individual Contributions
- **Pilot & QA Status:** `22/22` automated RC tests and `2.9M` backup/restore (`7/7` tables) pass; external `8–12` participant usability sessions (`0/0`), desktop walkthrough recording, independent cold-start test, and live Lighthouse checks remain open.
- **Limitations:** Governed by `docs/known_limitations.md`.
- **Individual Contributions (`Pending Developer 1 & Developer 2 Joint Agreement`):**
  - *Developer 1 (Technical Lead):* Backend architecture, FastAPI, Docker/CI, security & publication-boundary hardening, runtime kill switch, frontend SPA & MapLibre/Plotly integration. *(To be confirmed jointly.)*
  - *Developer 2 (Data & Release Verification):* Data ingestion, PostGIS spatial joins, Phase 5 scoring & golden workbook validation, Phase 6 backtest & ML feasibility audit, ground-truth sampling & release verification. *(To be confirmed jointly.)*

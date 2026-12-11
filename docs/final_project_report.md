# Final Project & Research Report — Neighbourhood Quality Score

**Document ID:** `docs/final_project_report.md`  
**Date:** `2026-12-11`  
**Methodology Version:** `v0.1-frozen` | **Release Classification:** `Internal Demonstration`

---

## 1. Problem & Target Users
Prospective NCR homebuyers lack transparent, evidence-backed neighbourhood comparisons that separate verified local amenities and environmental data from marketing claims, city-wide indices, and speculative infrastructure promises. This platform provides decision-support across **5 canonical Ghaziabad pilot localities** (`Vasundhara`, `Vaishali`, `Indirapuram`, `Pratap Vihar`, `Mohan Nagar`).

## 2. Data Acquisition, Validation & Geospatial Processing
- **Registry (`18` datasets):** `16` `public_with_attribution` + `2` restricted (`99acres_asking_prices_v1` `gated_pending_licensing`, `up_circle_rates_ghaziabad_v1` `internal_only`), auto-inventoried in `docs/generated/phase9_evidence_inventory.json`.
- **Geospatial Foundation:** PostgreSQL 16 + PostGIS 3.4 using WGS84 geodesic distances (`straight-line proximity ≠ road travel time`). Official municipal ward polygons remain unavailable (`boundary_availability_status = 'unavailable'`).
- **AQI (`cpcb_historical_24h_v1`, `68,054` observations):** Station-level 5-pollutant daily averages (`PM2.5`, `PM10`, `NO2`, `SO2`, `NH3`) with `>= 75%` seasonal coverage (`DJF, MAM, JJAS, ON`). `Pratap Vihar` relies on a station `5.055 km` away (`SCORE_AVAILABLE_WITH_LIMITATIONS`).
- **Education (`186` records) & Healthcare (`274` records):** OSM-derived geodesic accessibility (`1/3/5 km`), preserving school/college and hospital/clinic distinctions. Phase 8 `seed=42` sample audit identified non-hospital tags (e.g., pharmacies/vet clinics) in the raw healthcare table and noted external second-source field verification remains open.
- **Green Environment:** Post-monsoon Sentinel-2 NDVI (`10 m`, `>= 85%` valid pixels, `<= 15%` cloud) kept separate from OSM mapped green spaces (`565` features).

## 3. Scoring & Assessment Methodology
- **Current Quality Score (`v0.1-frozen`):** `5` domains (`AQI 0.25`, `Transit 0.25`, `Healthcare 0.20`, `Education 0.15`, `Green Environment 0.15`) using fixed normalization anchors (`config/scoring_spec_v0_1.json`), `S0–S4` weight sensitivity ranges, and `N=500` Monte Carlo coordinate jitter (`Mohan Nagar` `[48.04–55.50]`). `Water` and `Power` remain `SOURCE_UNAVAILABLE` (`0` denominator weight, never zero-imputed).
- **Future Infrastructure Assessment:** Completely decoupled from Current Quality Score. `INFRA-08` and `INFRA-09` remain `Proposed` without DPR sanction or GIS geometry (`2 < 10` sufficiency threshold); numerical scoring is **suppressed** (`CATEGORICAL_EVIDENCE_SUMMARY_ONLY`).

## 4. Historical Real-Estate Research, Backtest & ML Feasibility
- **Publication Track:** Enforced **Track A (Public Product)** vs **Track B (Internal Research)** at the SQL view, repository, and API boundaries (`public_property_price_observations` = `0` rows).
- **Infrastructure Backtest (`INFRA-04` Namo Bharat RRTS Priority Section, operational `2023-Q4`):** **Negative / Inconclusive.** Pre-trend divergence, a spurious `+7.464 pp` `2022-Q4` placebo DID, and negative post-`2023-Q4` DID estimates (`-2.54` to `-7.19 pp`) prohibit any causal appreciation claim.
- **ML Feasibility (`Gate 4`):** **Formally Deferred (`DEFERRED_FAILED_THRESHOLDS`).** Both `Flat/Apartment` (`5/7` failed) and `Builder Floor` (`7/7` failed) failed pre-committed thresholds (`200` rows, `10` localities, `20` quarters, `50` non-overlapping `4Q` windows). **Ridge regression was deferred, XGBoost was not attempted, and no numerical growth outlook is published.**

## 5. Pilot Findings, Architecture & Limitations
- **Usability Pilot Status:** Pre-registered `10`-task/`10`-question (Phase 7) and `11`-task/`12`-question (Phase 8) protocols are frozen in `docs/decisions.md` (`>= 80%` per-question bar). **`0` human participant sessions** have been executed yet (`Gate 6` open).
- **Architecture:** See `docs/architecture.md`. Includes runtime DB kill switch (`publication_overrides`), `22/22` passing RC regression tests, `2.9M` backup/restore verification, and `static_fallback/` read-only archive.
- **Canonical Limitations & Future Work:** Governed by `docs/known_limitations.md`. Future work prioritizes executing the external usability pilot, independent cold-start reproduction, legal review of Terms, and field verification of OSM facilities.

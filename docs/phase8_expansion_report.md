# Phase 8 — Task 8.3: Geographic Expansion Feasibility, Eligibility Calibration & Capacity Decision

**Document ID:** `docs/phase8_expansion_report.md`  
**Date:** `2026-12-11`  
**Policy Version:** `locality_eligibility_v1.0-frozen`  

---

## 1. Candidate Geographic Area (Part A)

Evaluated adjacent Ghaziabad and East-NCR residential zones beyond the 5 baseline localities:
- **Ghaziabad Candidates:** `Kaushambi`, `Kavi Nagar`, `Raj Nagar Extension`, `Crossings Republik`
- **Adjacent NCR Candidate:** `Noida Sector 62` (Gautam Buddh Nagar district)

---

## 2. Frozen Locality Eligibility Policy (`locality_eligibility_v1.0-frozen`) (Parts B & D)

| Dimension | Profile / Directory | Individual Indicator | Current Quality Score | Direct Comparison |
|---|---|---|---|---|
| **Geographic definition** | Defensible locality identity + verified/proxy point (`!= unknown`) | Required for spatial indicators | `coordinate_confidence != 'unknown'` | Must disclose proxy/boundary status |
| **AQI** | Optional | Station distance `<= 10.0 km`, `>= 75%` seasonal coverage (`DJF, MAM, JJAS, ON`) | **Mandatory domain** (`<= 5.0 km` full; `5.0–10.0 km` limited) | Flag station distance differences |
| **Green environment** | Optional | Post-monsoon Sentinel-2 NDVI (`>= 85%` valid pixels, `<= 15%` cloud) | **Mandatory domain** | Same season tag (`latest_post_monsoon`) |
| **Education & Healthcare** | Optional | OSM facility extraction + distance association | `>= 1` non-mandatory domain (`4/5` domains total) | Disclose crowd-mapped completeness |
| **Operational Transit** | Optional | Operational metro/RRTS/road proximity | Included domain | Straight-line ≠ travel time |
| **Crime & Real Estate** | Context only | District/city resolution preserved; `99acres` gated | **Prohibited from score** | Must not rank or attribute district crime |
| **Future Infrastructure** | Separate context | Official milestone + status | **Excluded from Current Score** | Separate categorical view |
| **Freshness & Ground Truth** | As-of date displayed | Meets staleness threshold | Passes `check-quality` | Unequal coverage flagged |

---

## 3. Original-Five Calibration (Part C)

| Locality | Geo Definition | AQI | Green (NDVI) | Education / Healthcare / Transit | Score Eligibility | Comparison Eligibility |
|---|---|---|---|---|---|---|
| **Vasundhara** | Pass (`high`) | Pass (`<= 5 km`) | Pass | Pass | **Pass (`SCORE_AVAILABLE`)** | Pass |
| **Vaishali** | Pass (`high`) | Pass (`<= 5 km`) | Pass | Pass | **Pass (`SCORE_AVAILABLE`)** | Pass |
| **Indirapuram** | Pass (`medium`) | Pass (`<= 5 km`) | Pass | Pass | **Pass (`SCORE_AVAILABLE`)** | Pass |
| **Pratap Vihar** | Pass (`high`) | **Limited** (`5.055 km`) | Pass | Pass | **Pass (`SCORE_AVAILABLE_WITH_LIMITATIONS`)** | Pass (flag AQI distance) |
| **Mohan Nagar** | **Limited** (`low` proxy) | Pass (`<= 5 km`) | Pass | Pass | **Pass (`SCORE_AVAILABLE_WITH_LIMITATIONS`)** | Pass (flag `low` proxy) |

*Calibration Result:* All 5 original localities pass without silent exemptions; `Pratap Vihar` and `Mohan Nagar` are explicitly surfaced as `SCORE_AVAILABLE_WITH_LIMITATIONS`.

---

## 4. Candidate Assessment & Rejected/Deferred Register (Part E)

| Candidate | Available / Missing in Current DB | Score & Comparison Eligibility | Decision & Reason |
|---|---|---|---|
| **Noida Sector 62** | No ingested locality, NDVI, or Gautam Buddh Nagar crime/benchmark context | **Ineligible** | **Rejected:** Cross-district scope (Gautam Buddh Nagar vs Ghaziabad) breaks V1 benchmark & crime comparability. |
| **Kaushambi** | Shares Vaishali/Indirapuram proximity; lacks verified locality node, NDVI buffer, & ground-truthed facilities | **Ineligible (Unvalidated)** | **Deferred:** Not ingested; exceeds two-developer capacity cap (`5`). |
| **Kavi Nagar** | Lacks verified locality boundary/centroid, NDVI buffer, & facility audit | **Ineligible (Unvalidated)** | **Deferred:** Exceeds capacity cap (`5`). |
| **Raj Nagar Extension** | Lacks verified centroid, nearby CPCB station check, NDVI buffer, & facility audit | **Ineligible (Unvalidated)** | **Deferred:** High initial validation effort (`~12 hrs`) + exceeds capacity cap (`5`). |
| **Crossings Republik** | Lacks verified centroid, AQI station coverage check (`> 5 km` likely), & NDVI buffer | **Ineligible (Unvalidated)** | **Deferred:** Weak AQI coverage risk + exceeds capacity cap (`5`). |

---

## 5. Geographic Selection-Effect Disclosure (Part F)

- Any future expansion cohort selected under `locality_eligibility_v1.0-frozen` is a **data-availability sample**, not a random sample of NCR localities.
- Better-documented urban sectors (near CPCB monitors and dense OSM mapping) are more likely to qualify than less-documented areas.
- Neither the current 5-locality cohort nor any future eligible cohort may be described as representative of NCR as a whole.

---

## 6. Two-Developer Maintenance Capacity Model & Cap (Part G)

| Cost Component | Effort Estimate |
|---|---|
| **Shared Annual Work** (CI/CD, security/deps, NHB/RBI/CPCB batch scripts, backups) | `24 hrs / year` |
| **Reserved Engineering & Ops Buffer** (bug fixes, issue triage, incident suppression) | `40 hrs / year` |
| **Per-Locality Annual Maintenance** (OSM/facility spot-checks, NDVI/AQI QA, errata) | `10 hrs / locality / year` |
| **Initial Validation per New Locality** (centroid, spatial joins, golden check, UI QA) | `12 hrs / new locality` (one-time) |

$$\text{Estimated Annual Maintenance (5 localities)} = 24 + 40 + (5 \times 10) = 114\text{ hrs/year}$$

- **Capacity Cap Decision:** With a realistic two-developer part-time maintenance budget of `~100–120 hrs/year`, **`5` localities is the maximum maintainable cap** for Phase 8 (`0` new localities added).

---

## 7. Data Freshness & Staleness Policy (Part H)

| Dataset Family | As-Of Period | Expected Review Interval | Staleness Threshold | Post-Threshold Behaviour |
|---|---|---|---|---|
| **CPCB 24h AQI (`cpcb_historical_24h_v1`)** | `2021-01-01` – `2026-11-30` | Annual / seasonal | `> 15 months` past window end | Flag stale in UI & `/sources`; suppress score if `> 24 months` stale |
| **Sentinel-2 NDVI (`sentinel2_ndvi_v1`)** | `2021-10-11` – `2026-11-29` | Annual post-monsoon (`Oct–Nov`) | `> 15 months` past last post-monsoon | Flag stale; suppress green-cover score if `> 24 months` stale |
| **OSM Facilities & Transit** | `2026-12-03` – `2026-12-06` | Semi-annual spot-check | `> 12 months` without check | Display as-of date & crowd-mapped caveat; review reported issues |
| **NCRB Crime (`crime_ghaziabad_historical_v1`)** | `2010` – `2022` | Annual official release | `> 36 months` lag | Retain `context_only` label with explicit publication-year disclosure |
| **NHB RESIDEX & RBI HPI** | `2025-Q4` / `2025-Q1` | Quarterly official release | `> 6 months` past latest quarter | Display latest available quarter; never extrapolate |
| **Official Infra Register (`INFRA-01..09`)** | `2009` – `2026-02-22` | Semi-annual / milestone-driven | `> 12 months` unverified | Flag unverified status; keep `INFRA-08/09` numeric score suppressed |

---

## 8. Task 8.4: Existing-Locality Depth Audit & Pipeline Regression (`2026-12-11`)

Because Phase 8 selected **0 new localities** (`capacity cap = 5`), Task 8.4 executed **Part D (Proportionate Depth Audit of the Existing Five)** and **Part H (Pipeline & Golden-Value Regression)**:

1. **Geographic Reference & AQI Weak-Point Audit:**
   - **Mohan Nagar:** Confirmed `coordinate_confidence = 'low'` (`node:6397652318`, `28.678537, 77.384003`, `N=500` Monte Carlo spread `[48.04–55.50]`). Preserved with explicit proxy disclosure (`SCORE_AVAILABLE_WITH_LIMITATIONS`).
   - **Pratap Vihar:** Confirmed `5.055 km` AQI station distance (`> 5.0 km` full-confidence threshold), triggering `SCORE_AVAILABLE_WITH_LIMITATIONS`.
2. **Deterministic `seed = 42` Facility & Spatial Sample Audit (`10` Edu + `10` HC + `3` Transit + `2` Green):**
   - **Database Totals:** `186` education facilities, `274` healthcare facilities, `613` transit assets, `565` green spaces; `0` invalid coordinates (`bad_coords = 0`).
   - **Education Sample (`10` records):** `8/10` named institutions (e.g., `Indraprastha Engineering College`, `Arwachin International School`, `Holy Angels Senior Secondary School`); `2/10` unnamed OSM ways (`osm_way_76965008`, `osm_way_352199817`).
   - **Healthcare Sample (`10` records):** Identified `1/10` unnamed way (`osm_way_352730718`) and non-hospital/non-clinic OSM tags in the broader healthcare table (`Rise Vet clinic`, `Davaindia generic pharmacy`, `Mahi Medical Store`) alongside hospitals/clinics (`Om Arpan Nursing Home`, `R.N. Hospital`, `Tewari Eye Centre, Vaishali`).
   - **Transit & Green Sample (`5` records):** `Delhi - Meerut Expressway` (`expressway`, `operational`), `Unnamed_Corridor` (`elevated_road`), `Nand Nagari Flyover` (`elevated_road`), `Panchsheel Park`, `osm_way_76593289` (`name=None`).
   - **Honest Verification Scope:** Database schema, coordinate validity, and category integrity are verified; independent second-source field verification (official directories/satellite spot-checks) for the sampled records remains required before claiming `>= 85%` / `>= 80%` external ground-truth match rates.
3. **Pipeline, Schema & Scoring Regression (`pytest`):**
   - `pytest tests/test_data_contracts.py tests/test_database_schema.py tests/scoring/test_current_quality_engine.py tests/test_phase7_e2e_and_failure_states.py -q`: **`25 passed, 5 warnings in 25.15s`** (original 5 localities' scores and golden-value baseline unchanged).

---

## 9. Task 8.5: Golden Regression, Normalization Anchors & Comparison Fairness (`2026-12-11`)

1. **Original-Five Golden Regression (`tests/test_phase8_golden_regression_and_anchors.py`):**
   - Verified `vasundhara`, `vaishali`, `indirapuram`, `pratap-vihar`, and `mohan-nagar` against persisted `v0.1-frozen` `score_snapshots` (`overall_score`, `sensitivity_min`, `sensitivity_max`, `publication_state`) and asserted byte-identical canonical JSON serialization (`2 passed in 15.36s`).
2. **Fixed Normalization Anchors:**
   - Verified anchors are loaded solely from `config/scoring_spec_v0_1.json` (`load_scoring_spec()`), e.g. `IND-GRN-01` (`min_pct=0.0`, `max_pct=60.0`) and `IND-TRN-01` (`d0_km=1.5`, `r_max_km=10.0`, `A50=1.5`), and that evaluating `1` locality vs all `5` localities yields byte-identical normalized values.
3. **Explicit Locality Comparison Rule (`ComparisonMatrixTable.tsx`):**
   - Shows **only common available indicators** across all selected localities by default, with an optional toggle (`Show Unavailable / Locality-Specific`) for separate inspection.
   - Displays per-locality data coverage (`availCount/total`) and `coordinate_confidence` in every locality column header; never ranks or declares a winner.
4. **Publication-Boundary, Performance & Backup Parity:**
   - Phase 7 security/publication-boundary (`20/20`), warm API `p95` (`<= 163.2 ms`), and backup/restore (`7/7` tables) remain verified; live browser Lighthouse/axe & mobile 4G timing remain pending pre-pilot browser QA.

### Gate 5 — Expanded Platform Integrity: **PASS (Technical & Golden Regression Verified)**


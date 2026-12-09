# Phase 6 — Task 6.1: Data Readiness, Licensing & Publication Track Decision

**Document Status:** Task 6.1 Complete (Gate 1 Decision Recorded; Pending Developer 1 & Developer 2 Joint Sign-Off)  
**Date:** `2026-12-10`  
**Phase:** Phase 6 — Historical Real Estate Market Analysis, Infrastructure Backtest & Growth Outlook  
**Independence Guarantee:** Strictly independent of Phase 5 Current Neighbourhood Quality Scores and Future Infrastructure Assessment (`v0.1-frozen`).

---

## 1. Executive Summary & Gate 1 Decision

Before any Phase 6 historical backtest or predictive modelling begins, **Gate 1** requires auditing all real-estate and infrastructure datasets, verifying data rights, classifying every source, and committing to a publication track.

- **Selected Publication Track:** **Track A (Public Product Track) + Track B (Internal Research Track) Strict Separation**.
  - **Public Product (Track A):** Any public API or frontend page may display **only** licensed or publicly eligible city-level market benchmarks (`NHB RESIDEX` Ghaziabad and `RBI HPI` Delhi), retaining explicit city-level geographic labels and source attribution. No `99acres` observations, locality-level asking-price aggregates, derived metrics, or model predictions may be exposed via public APIs or UI.
  - **Internal Research (Track B):** `99acres`-based historical asking-price analysis, the Phase 6 historical infrastructure backtest, and experimental growth-outlook baselines/models remain strictly inside internal research scripts, notebooks, and internal reports (`backend/research/`).
- **Initial ML Feasibility Verdict:** **Deferral of complex ML (XGBoost) is expected.** Across `5` pilot localities and `19` complete quarters (`2022-Q1`–`2026-Q3`, excluding partial `2026-Q4`), `Flat/Apartment` has `89/95` (`93.7%`) observations (`65` overlapping `4Q` forward pairs; `~16.2` effective independent observations) and `Builder Floor` has `69/95` (`72.6%`) observations (`48` overlapping `4Q` pairs; `~12.0` effective independent observations, with `Mohan Nagar` having only `2/20` quarters). Simple baselines and descriptive/econometric backtests are prioritized over XGBoost.

---

## 2. Audited Dataset Inventory & DB-vs-CSV Reconciliation

All counts below were verified directly against PostgreSQL (`neighbourhood_score`) and Phase 2/3 research artifacts on `2026-12-10`.

| Dataset ID (`source_datasets`) | Table / File | Audited Row Count | Geographic Scope | Temporal Range | Key Reconciliation & Quality Notes |
|---|---|---|---|---|---|
| `99acres_asking_prices_v1` | `property_price_observations` | `167` DB rows (`94` Flat/Apartment, `73` Builder Floor) | `5` canonical localities (`validated_localities.json`) | `2022-Q1` to `2026-Q4` (`20` quarters) | `area_basis = Super Built up Area`, `price_type = asking_price`, unit `₹/sqft`. `9` rows in `2026-Q4` have `is_partial_period = True` (`"Till Nov 2026"`). `33` missing cells concentrated in `Pratap Vihar` (`12`) and `Mohan Nagar` (`21`). |
| `nhb_residex_ghaziabad_v1` | `market_benchmarks` | `57` DB rows (`31` `HPI@Assessment`, `26` `HPI@Market`) | Ghaziabad (city-level only) | `HPI@Assessment`: `2018-Q2`–`2025-Q4`; `HPI@Market`: `2018-Q2`–`2024-Q3` | Base `2017-18=100`. `HPI@Market` discontinued / `N/A` after `2024-Q3`. Never label as locality-level prices. |
| `rbi_hpi_delhi_v1` | `market_benchmarks` | `60` DB rows (`61` CSV rows) | Delhi (city-level only) | `2010-Q2` to `2025-Q1` | Base `2010-11=100` (`registered_housing_transactions`). CSV `market_benchmark_series.csv` contained a duplicate `2020-Q3` row (`61` total), deduplicated to `60` unique quarters on DB ingestion (`ON CONFLICT DO NOTHING`). Never label as Ghaziabad. |
| `up_circle_rates_ghaziabad_v1` | `circle_rate_series.csv` | `0` usable numeric rows | Ghaziabad SRO-1 / SRO-2 | 2024–2025 PDFs | `3` scanned Hindi SRO PDFs (`ghaziabad_2024_effective_sro1.pdf`, `ghaziabad_2025_amendment_sro1.pdf`, `ghaziabad_2025_amendment_sro2.pdf`) requiring Hindi OCR; deferred. |
| `official_infra_register_v1` | `infrastructure_projects` | `9` projects (`INFRA-01`–`09`) | Ghaziabad / NCR corridor | Announcements `2009`–`2019` | `INFRA-01`–`07` `operational`; `INFRA-08`–`09` `proposed`. `announcement_date` and `construction_start_date` populated where applicable; `actual_completion_date` is currently `NULL` in DB and requires verification/enrichment before Task 6.2 backtesting. |
| `infra_project_impact_sample_v1` | `project_locality_impact` | Preliminary links | `5` pilot localities × `INFRA-01`–`09` | Static | Straight-line distance from proxy locality centroids; requires historical date & geometry verification in Task 6.2. |
| *(Reference snapshot)* UP Govt IGRS 1Y Tx | `historical_price_data_availability.md` | `1` snapshot summary (`1,440` tx across 5 localities) | `5` pilot localities | 1-year window only | Mentioned in Phase 2 audit (`Vasundhara` `429`, `Vaishali` `561`, `Indirapuram` `183`, `Pratap Vihar` `249`, `Mohan Nagar` `18`). Not a quarterly time series; not ingested into `property_price_observations`. |

---

## 3. Data Rights & Licensing Verification (10-Dimension Matrix)

| Dataset | 1. Source & Owner | 2. Applicable Terms & Licence | 3. Collection Method | 4. Storage Permission | 5. Internal Analysis | 6. Retain Derived Metrics | 7. Public Display | 8. Redistribution | 9. Attribution Requirement | 10. Automated Collection Restrictions |
|---|---|---|---|---|---|---|---|---|---|---|
| `99acres_asking_prices_v1` | 99acres.com (Info Edge India Ltd.) | Proprietary website Terms of Use; no commercial/API redistribution licence | Manual / research extraction (`backend/research/real_estate_prices`) | Internal DB only (`gated_pending_licensing`) | Permitted for non-commercial internal research only | Internal research artifacts only; **not** for public API/UI | **PROHIBITED** (`PublicationPolicy` blocks public exposure) | **PROHIBITED** | N/A (not publicly displayed) | Automated scraping/redistribution restricted by ToS |
| `nhb_residex_ghaziabad_v1` | National Housing Bank (NHB), Govt. of India | Official public statistical publication | Downloaded official RESIDEX tables | Permitted | Permitted | Permitted with city-level label | **Permitted** (`public_with_attribution`) | Permitted with attribution & city label | `"Source: National Housing Bank (NHB) RESIDEX (Ghaziabad City)"` | Respect official portal rate/access norms; static quarterly release |
| `rbi_hpi_delhi_v1` | Reserve Bank of India (RBI) | Official public statistical publication | Downloaded RBI DBIE / HPI release | Permitted | Permitted | Permitted with city-level label | **Permitted** (`public_with_attribution`) | Permitted with attribution & city label | `"Source: Reserve Bank of India (RBI) House Price Index (Delhi)"` | Respect RBI DBIE access norms; static quarterly release |
| `up_circle_rates_ghaziabad_v1` | UP Stamp & Registration Dept. (IGRS UP) | Public government notification PDFs | Downloaded official SRO PDFs | Permitted (raw PDFs) | Permitted internally if OCR'd | Excluded (`0` numeric rows) | **Not applicable** (`internal_only`, `0` rows) | Not applicable | Govt. of UP Stamp & Registration | Scanned PDFs; no automated portal bypass |
| `official_infra_register_v1` | DMRC, NCRTC, NHAI, UP PWD / GDA | Official public government/operator disclosures | Curated from official press releases & DPR summaries | Permitted | Permitted | Permitted | **Permitted** (`public_with_attribution`) | Permitted with attribution | Cite respective operator/authority (DMRC, NCRTC, NHAI, GDA) | Manual curation from public disclosures |
| `infra_project_impact_sample_v1` | Project-derived spatial links | Internal derived spatial geometry | PostGIS / proxy-point calculation | Permitted | Permitted | Permitted with limitation notes | **Permitted** (`public_with_attribution`) | Permitted with limitation notes | Internal calculation from `official_infra_register_v1` & `validated_localities.json` | None (internal computation) |

### Enforcement Verification
`backend/app/services/publication_policy.py` (`PublicationPolicy`) and the PostgreSQL view `public_property_price_observations` enforce `publication_eligibility IN ('public', 'public_with_attribution')`, returning `SOURCE_NOT_CLEARED` for `99acres_asking_prices_v1` in `IndicatorService.get_property_prices`.

---

## 4. Six-Category Dataset Classification & Publication Eligibility

| Dataset | Task 6.1 Classification | `scoring_eligibility` (Phase 5) | `ml_eligibility` (Phase 6) | `publication_eligibility` | Allowed Phase 6 Role |
|---|---|---|---|---|---|
| `99acres_asking_prices_v1` | **Locality-level asking-price observations** *(and **Internal research-only dataset**)* | `ineligible` | `conditional` | `gated_pending_licensing` | Internal research backtest & experimental ML feasibility only; **zero** public API/UI exposure |
| `nhb_residex_ghaziabad_v1` | **City-level market benchmark** | `context_only` | `yes` | `public_with_attribution` | Public & internal city-level market control (Ghaziabad) |
| `rbi_hpi_delhi_v1` | **City-level market benchmark** | `context_only` | `yes` | `public_with_attribution` | Public & internal city-level market control (Delhi; never labelled Ghaziabad) |
| `up_circle_rates_ghaziabad_v1` | **Ineligible or unavailable dataset** | `ineligible` | `no` | `internal_only` | Excluded (`0` usable rows from scanned Hindi PDFs) |
| *(None available as quarterly series)* | **Locality-level transaction-price observations** | N/A | N/A | N/A | **Unavailable** as a historical quarterly series (UP Govt 1Y snapshot is non-quarterly) |
| `official_infra_register_v1` & `infra_project_impact_sample_v1` | **Infrastructure evidence** | `conditional` | `conditional` | `public_with_attribution` | Historical exposure reconstruction (Task 6.2) after verifying operational/milestone dates |

---

## 5. Initial Data & ML Feasibility Audit

### 5.1 Locality-Quarter Coverage & Missingness (`99acres_asking_prices_v1`)
Total raw grid: `5` localities × `20` quarters (`2022-Q1`–`2026-Q4`) × `2` property categories = `200` potential cells, of which **`167` (`83.5%`)** are observed and **`33` (`16.5%`)** are missing. Excluding the `9` partial-quarter observations in `2026-Q4` (`"Till Nov 2026"`), there are `19` complete quarters (`2022-Q1`–`2026-Q3`).

| Locality | `Flat/Apartment` (of 20Q) | Missing Quarters (`Flat/Apartment`) | `Builder Floor` (of 20Q) | Missing Quarters (`Builder Floor`) |
|---|---|---|---|---|
| **Indirapuram** | `20/20` | None | `20/20` | None |
| **Vaishali** | `20/20` | None | `20/20` | None |
| **Vasundhara** | `20/20` | None | `20/20` | None |
| **Pratap Vihar** | `17/20` | `2023-Q4`, `2024-Q1`, `2025-Q4` | `11/20` | `2023-Q3`–`2024-Q2`, `2024-Q4`, `2025-Q1`, `2026-Q1`–`2026-Q3` |
| **Mohan Nagar** | `17/20` | `2023-Q4`, `2024-Q1`, `2025-Q4` | `2/20` | `2022-Q3`–`2026-Q4` (`18` missing) |
| **Total (All 20Q)** | **`94/100` (`94.0%`)** | `6` missing | **`73/100` (`73.0%`)** | `27` missing |
| **Total (19 Complete Qs)** | **`89/95` (`93.7%`)** | `6` missing | **`69/95` (`72.6%`)** | `26` missing |

- **Property category consistency:** `Flat/Apartment` and `Builder Floor` must never be pooled without explicit category separation; `Mohan Nagar` Builder Floor (`2/20`) is unusable for time-series modelling.
- **Price unit & basis consistency:** Consistent `₹/sqft` on `Super Built up Area`, `asking_price` only.

### 5.2 Forward-Target Effective Sample Size (Complete Quarters `2022-Q1`–`2026-Q3`)
Overlapping forward return windows (`t -> t+h`) induce strong serial correlation across `h` consecutive quarters, reducing the effective independent sample size roughly by factor `h`:

| Property Category | `1Q` Forward Pairs (Effective `~N/1`) | `2Q` Forward Pairs (Effective `~N/2`) | `4Q` Forward Pairs (Effective `~N/4`) |
|---|---|---|---|
| **Flat/Apartment** | `80` (`~80.0`) | `73` (`~36.5`) | `65` (`~16.2`) |
| **Builder Floor** | `62` (`~62.0`) | `56` (`~28.0`) | `48` (`~12.0`) |

### 5.3 Initial ML Feasibility Conclusion
1. **No Locality-Level Transaction Series:** Only asking-price quotes (`99acres`) exist at the locality-quarter level, and they are restricted to internal research.
2. **Small Effective Sample Size:** With only `5` localities and `~16.2` effective independent `4Q` observations for `Flat/Apartment` (`~12.0` for `Builder Floor`), non-linear tree ensembles (XGBoost) face severe overfitting risk—especially under chronological splits with embargo and Leave-One-Locality-Out (LOLO) cross-validation.
3. **Expected Outcome:** Simple baselines (historical mean, market-benchmark Ridge regression) and the **Historical Infrastructure Backtest** (Task 6.2) are feasible for **internal research**, whereas **XGBoost deferral** is the expected, methodologically sound outcome unless pre-committed Task 6.3 eligibility thresholds are met.

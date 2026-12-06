# Final Historical Real Estate Price Data Integrity Audit (Task 2.8)

**Audit Date:** `2026-12-06`  
**Audit Script:** `backend/research/real_estate_prices/scripts/final_price_data_audit.py`  
**Machine-Readable Outputs:** `backend/research/real_estate_prices/data/processed/audit/`

---

## 1. Executive Summary

All `167` locality-level asking-price rows (`99acres`, `2022-Q1` to `2026-Q4`) and `118` market-benchmark rows (`NHB RESIDEX` + `RBI HPI`) pass source-level integrity checks with **zero duplicate records** and **zero fabricated values**. Three important caveats apply: (1) **all `9` `2026-Q4` locality observations** (not only Indirapuram) are **partial quarters** (`Till Nov 2026`), (2) `Pratap Vihar` and `Mohan Nagar` have `33` missing `locality × category × quarter` cells, and (3) the 3 downloaded Ghaziabad Circle Rate PDFs are scanned image documents with noisy Hindi OCR, so `circle_rate_series.csv` remains header-only.

**ML Feasibility Verdict:** **`EXPERIMENTAL_PIPELINE_ONLY`**

---

## 2. Actual Verified Counts

| Layer / Dataset | Verified Rows | Details |
|---|---:|---|
| `locality_price_sample.csv` / `locality_price_extended.csv` | `167` | `Vasundhara` (`40`), `Vaishali` (`40`), `Indirapuram` (`40`), `Pratap Vihar` (`28`), `Mohan Nagar` (`19`); `94` `Flat/Apartment` + `73` `Builder Floor` |
| `market_benchmark_series.csv` | `118` | `31` NHB RESIDEX `HPI@Assessment` (Ghaziabad) + `26` NHB RESIDEX `HPI@Market` (Ghaziabad) + `61` RBI HPI `2010-11=100` (Delhi) |
| `circle_rate_series.csv` | `0` | Header-only (`3` scanned PDFs in `data/raw/up_circle_rates/`) |

---

## 3. Audit Methodology & Source-by-Source Verification

1. **Audit A — Locality Asking-Price Integrity (`PASS`):**
   - Verified 100% row-count parity across the 5 `data/interim/99acres_*_extracted.csv` files (`167` rows), `locality_price_sample.csv` (`167`), and `locality_price_extended.csv` (`167`).
   - Confirmed `0` duplicate `(locality, quarter, property_type, source)` rows, `0` invalid `YYYY-QN` formats, `0` non-positive prices, `100%` `price_type = asking_price`, `100%` `area_basis = Super Built up Area`, and strict separation of `Flat/Apartment` (`94`) and `Builder Floor` (`73`).
2. **Audit B — Temporal Coverage & Partial Quarters (`PASS WITH CAVEAT`):**
   - Built full `5 × 2 × 20 = 200` `locality × property_category × quarter` matrix (`price_temporal_coverage_audit.csv`): `158` full `OBSERVED`, `9` `PARTIAL`, and `33` `MISSING`.
   - **Partial Quarters (`price_partial_quarters.csv`):** All `9` `2026-Q4` rows (all 5 localities for `Flat/Apartment`, and 4 localities for `Builder Floor`) carry `observation_period = "Till Nov 2026"` and are flagged `PARTIAL`.
   - **Missing Quarters (`price_missing_quarters.csv`):**
     - `Pratap Vihar` `Flat/Apartment` (`3` missing): `2023-Q4`, `2024-Q1`, `2025-Q4`.
     - `Pratap Vihar` `Builder Floor` (`9` missing): `2023-Q3`, `2023-Q4`, `2024-Q1`, `2024-Q2`, `2024-Q4`, `2025-Q1`, `2026-Q1`, `2026-Q2`, `2026-Q3`.
     - `Mohan Nagar` `Flat/Apartment` (`3` missing): `2023-Q4`, `2024-Q1`, `2025-Q4`.
     - `Mohan Nagar` `Builder Floor` (`18` missing): `2022-Q3` through `2026-Q4` (only `2022-Q1` and `2022-Q2` observed).
3. **Audit C — NHB RESIDEX & RBI HPI (`PASS WITH CAVEAT`):**
   - `benchmark_source_verification.csv` & `benchmark_data_quality_audit.csv`: `0` mismatches between `nhb_residex_ghaziabad_extracted.csv` (`four_qtr_avg_index`) and `ghaziabad_residex_base_2017_18.xls` (`HPI@Assessment` `2018-Q2`–`2025-Q4`; `HPI@Market` `2018-Q2`–`2024-Q3` with `Dec 2024`–`Dec 2025` `N/A` upstream). Current-quarter `composite_index` was captured from the NHB `View Table` DOM (not included in `.xls`). All 3 carpet-area categories (`<=60`, `60–110`, `>110 sq.mt.`) are preserved in `nhb_residex_ghaziabad_extracted.csv`.
   - `rbi_hpi_delhi_2010_11` (`61` rows, `2010-Q2`–`2025-Q1`) matches `rbi_hpi_2010_11.csv` 100% (`0` mismatches, `0` duplicates), and `0` Ghaziabad rows exist in the `2010-11=100` series. Neither index is converted to `₹/sqft`.
4. **Audit D — Circle-Rate PDF OCR Readiness (`PASS WITH CAVEAT`):**
   - All 3 PDFs (`ghaziabad_2024_effective_sro1.pdf` 105p, `ghaziabad_2025_amendment_sro1.pdf` 8p, `ghaziabad_2025_amendment_sro2.pdf` 7p) are scanned image PDFs.
   - `tesseract` (`hin+eng`) + `pdftoppm` are installed; test OCR on `sro1_2025` page 1 confirmed the 2025 PDF is a partial amendment to the `11.09.2024` schedule, but digit/date OCR was noisy (`11.09.2024` read as `44.09.2024`, handwritten dates garbled). Thus `circle_rate_series.csv` remains header-only pending manual verification.

---

## 4. ML Feasibility Verdict (`EXPERIMENTAL_PIPELINE_ONLY`)

- **Why not production-ready:** `17–20` quarters across `5` localities (`167` total rows across 2 distinct property segments) is too small and short for a robust predictive model; `asking_price` reflects seller quotes rather than UP Govt registered transactions (`₹5,050–₹8,449/sqft` 1Y registered vs `₹10,000–₹11,650/sqft` asking); `2026-Q4` is partial (`Till Nov 2026`); and `Pratap Vihar`/`Mohan Nagar` have `33` missing cells.
- **What IS feasible:** Prototyping a leak-free baseline pipeline (e.g., `Flat/Apartment` only on `2022-Q1`–`2026-Q3` complete quarters, chronological train/validation split, simple linear/ridge/naive momentum baseline) with **NHB RESIDEX (Ghaziabad)** and **RBI HPI (Delhi)** as strictly separated city-level context features.

# Price Data Source Register (Task 2.8)

**Retrieval / Investigation Date:** `2026-12-06`  
**Pilot Localities:** Vasundhara, Vaishali, Indirapuram, Pratap Vihar, Mohan Nagar (Ghaziabad, NCR)

---

## 1. Master Source Register

| Source | Data type | Geographic resolution | Frequency | Historical coverage | Access method | Price type | ML suitability |
|---|---|---|---|---|---|---|---|
| **99acres** (`99acres.com`) | Property portal | Locality & sub-locality (Khands/Sectors) | Current snapshot + interactive historical chart | Multi-year chart rendered in frontend; no bulk historical CSV/API | Web UI / manual compilation (no public API) | `asking_price` (₹/sq ft) | **A. Locality-level ML candidate** *(after manual quarterly extraction & validation)* |
| **Magicbricks** (`magicbricks.com` / PropIndex) | Property portal + quarterly report | Locality + weighted city index | Quarterly (PropIndex) + current listings | Multi-year quarterly PropIndex reports (PDF/microsite) | Web UI / PDF reports (no public API) | `asking_price` (₹/sq ft) | **A. Locality-level ML candidate** *(PropIndex quarterly locality rates + context)* |
| **Housing.com** (`housing.com`) | Property portal | Locality (strongest for Indirapuram, Vaishali, Vasundhara) | Current snapshot + interactive chart | Visual trend charts; no numeric CSV/API download | Web UI (no public API) | `asking_price` (₹/sq ft) | **A. Locality-level ML candidate** *(supplementary asking-price validation only)* |
| **NHB RESIDEX** (`residex.nhbonline.org.in`) | Official housing price index | City-level (**Ghaziabad** included in 50-city `2017-18=100` series) | Quarterly | Multi-year quarterly (`2017-18` base; prior `2012-13` series) | Interactive portal + **Excel export** | `housing_price_index` (`HPI@Assessment` & `HPI@Market`) | **B. Market-context benchmark** *(city-level only; cannot replace locality target)* |
| **RBI House Price Index (HPI)** (`data.rbi.org.in/DBIE/`) | Official central bank HPI | City-level (`2010-11=100` 10 cities: **Delhi** only; `2022-23=100` 18 cities: **Delhi + Ghaziabad**) | Quarterly | `2010-11` series (no Ghaziabad); `2022-23` series (shorter window, includes Ghaziabad) | RBI DBIE portal (**Excel / CSV** export) | `housing_price_index` (registration/transaction-based) | **B. Market-context benchmark** *(macro trend sanity check only)* |
| **UP Circle Rates** (`ghaziabad.nic.in`, `igrsup.gov.in`) | Government stamp-duty valuation schedule | SRO / Tehsil / Road-width & colony/sector zones | Periodic administrative revisions | Current + archived PDF schedules | `ghaziabad.nic.in` PDFs; `igrsup.gov.in` (**CAPTCHA-gated** search) | `circle_rate` (₹/sq m; flats sometimes ₹/sq yd) | **C. Government valuation benchmark** *(NOT market price; never use as ML target)* |
| **Kaggle Housing Datasets** (e.g., *Delhi House Price Prediction*, *Delhi-NCR real estate*) | Third-party static scrape | Mixed Delhi-NCR / city snapshots | Static snapshot (no verified multi-year quarterly series) | Snapshot only | Kaggle CSV download | `asking_price` (unverified provenance) | **D. Experimental-only data** (`experimental_only` — pipeline testing only) |

---

## 2. Detailed Source Notes

### A. Locality-Level ML Candidates (Portals)
- **99acres:** Tracks seller/broker asking prices (`₹/sq ft`) and distinguishes apartments vs. builder floors. No official public API or bulk CSV export exists; historical charts are rendered dynamically in the frontend.
- **Magicbricks (PropIndex):** Quarterly PropIndex publishes locality-level average `₹/sq ft` and QoQ shifts alongside a search-volume-weighted city index, based on cleansed active asking listings (not registered transactions).
- **Housing.com:** Publishes current locality `₹/sq ft` ranges and visual trend charts; numeric historical tables are not exposed for bulk download.

### B. Official Market-Context Benchmarks
- **NHB RESIDEX:** Covers **Ghaziabad** directly in its 50-city `FY 2017-18 = 100` quarterly series with two distinct indices: `HPI@Assessment` (bank/HFC valuations) and `HPI@Market` (under-construction builder/broker surveys) across 3 carpet-area buckets ($\le 60$, $60\text{–}110$, $>110\text{ m}^2$), using Laspeyres methodology. Provides Excel export on `residex.nhbonline.org.in`.
- **RBI HPI:** Official registration-based quarterly index on RBI DBIE (`Excel`/`CSV`). Critically, the long `2010-11=100` series (10 cities) covers **Delhi** but **not Ghaziabad**; the revised `2022-23=100` series (18 cities) adds **Ghaziabad** explicitly.

### C. Government Valuation Benchmark
- **UP Circle Rates:** Published per Sub-Registrar Office (SRO-1 to SRO-5 in Ghaziabad) in `₹/sq m` (plots) and `₹/sq yd` or `₹/sq m` (flats/floors), segmented by road width (`<=9m`, `9–18m`, etc.). `igrsup.gov.in` gates interactive lookups behind a CAPTCHA; `ghaziabad.nic.in` hosts PDF schedules.

### D. Experimental-Only Data
- **Kaggle datasets:** Useful strictly to test `normalize_price_data.py`, `detect_duplicate_listings.py`, and `aggregate_quarterly_prices.py`. Marked `experimental_only` and never mixed with real Ghaziabad locality targets.

# Task 6.2 — Historical Real Estate Market Analysis Report (Internal Research Track B)

**Track:** Track B — Internal Research Only (`99acres_asking_prices_v1` is `gated_pending_licensing`; **no** public API/UI exposure)  
**Date:** `2026-12-10`  
**Pipeline:** `backend/research/real_estate_prices/scripts/task6_2_market_analysis.py`  
**Validated Dataset:** `backend/research/real_estate_prices/data/processed/task6_2_validated_market_dataset.csv`  
**Appreciation Series:** `backend/research/real_estate_prices/data/processed/task6_2_appreciation_series.csv`

---

## 1. Observation Structure & Data Scope

- **Source:** `99acres_asking_prices_v1` (`property_price_observations` table in PostgreSQL), `167` observations across `5` canonical pilot localities (`validated_localities.json`).
- **Price Type & Area Basis:** `100%` `asking_price` (`₹/sqft`, `Super Built up Area`), strictly separated from registered transaction prices and official HPI benchmarks.
- **Property Categories:** `Flat/Apartment` (`94` rows) and `Builder Floor` (`73` rows). Sub-BHK composition (`property_type_mix`) is not exposed by the source tooltips.
- **Listing Counts & Collection Date:** `collection_date` is `2026-12-06` for all `167` rows. **`listing_count` (`sample_count`) is unavailable in the original 99acres Highcharts DOM tooltip** and is preserved as blank/`NULL` (never fabricated).
- **Primary Defensible Window:** `19` complete quarters from `2022-Q1` to `2026-Q3` (`4.5` years). The `9` observations in `2026-Q4` (`"Till Nov 2026"`) are flagged `is_partial_period = True` and excluded from primary CAGR calculations.

---

## 2. Appreciation Measures by Locality & Property Category (Complete Quarters)

Formula: $\text{CAGR} = \left(\frac{P_{\text{end}}}{P_{\text{start}}}\right)^{1/n} - 1$, where $n$ is exact elapsed years between comparable `start` and `end` quarters of the same `price_type`, `property_category`, and `area_basis`.

| Locality | Property Category | Complete Obs (`n/19`) | Window (`n` yrs) | $P_{\text{start}}$ (₹/sqft) | $P_{\text{end}}$ (₹/sqft) | Multi-Year Apprec. | Complete-Q CAGR | Sensitivity: CAGR incl. `2026-Q4` Partial | Latest Complete YoY (`Quarter`) | Status |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---|
| **Indirapuram** | `Flat/Apartment` | `19/19` (`100.0%`) | `2022-Q1`–`2026-Q3` (`4.5`) | `5,000` | `10,750` | `+115.00%` | **`18.54%`** | `17.83%` | `+9.14%` (`2026-Q3`) | Available |
| **Vaishali** | `Flat/Apartment` | `19/19` (`100.0%`) | `2022-Q1`–`2026-Q3` (`4.5`) | `5,800` | `11,250` | `+93.97%` | **`15.86%`** | `15.82%` | `+16.58%` (`2026-Q3`) | Available |
| **Vasundhara** | `Flat/Apartment` | `19/19` (`100.0%`) | `2022-Q1`–`2026-Q3` (`4.5`) | `4,800` | `11,000` | `+129.17%` | **`20.24%`** | `19.75%` | `+22.22%` (`2026-Q3`) | Available |
| **Pratap Vihar** | `Flat/Apartment` | `16/19` (`84.2%`) | `2022-Q1`–`2026-Q3` (`4.5`) | `4,250` | `9,550` | `+124.71%` | **`19.71%`** *(lim.)* | `19.74%` | `+32.64%` (`2026-Q3`) | Available *(3 missing Qs)* |
| **Mohan Nagar** | `Flat/Apartment` | `16/19` (`84.2%`) | `2022-Q1`–`2026-Q3` (`4.5`) | `4,950` | `10,800` | `+118.18%` | **`18.93%`** *(lim.)* | `15.96%` | `+28.57%` (`2026-Q3`) | Available *(3 missing Qs)* |
| **Indirapuram** | `Builder Floor` | `19/19` (`100.0%`) | `2022-Q1`–`2026-Q3` (`4.5`) | `4,900` | `9,800` | `+100.00%` | **`16.65%`** | `13.39%` | `+13.95%` (`2026-Q3`) | Available |
| **Vaishali** | `Builder Floor` | `19/19` (`100.0%`) | `2022-Q1`–`2026-Q3` (`4.5`) | `5,450` | `10,000` | `+83.49%` | **`14.44%`** | `10.75%` | `+25.00%` (`2026-Q3`) | Available |
| **Vasundhara** | `Builder Floor` | `19/19` (`100.0%`) | `2022-Q1`–`2026-Q3` (`4.5`) | `4,750` | `9,250` | `+94.74%` | **`15.96%`** | `12.18%` | `+27.59%` (`2026-Q3`) | Available |
| **Pratap Vihar** | `Builder Floor` | `10/19` (`52.6%`) | `2022-Q1`–`2025-Q4` (`3.75`) | `3,900` | `6,300` | `+61.54%` | **`13.64%`** *(sparse)* | `14.60%` | `+38.89%` (`2025-Q3`) | Limited *(9 missing Qs)* |
| **Mohan Nagar** | `Builder Floor` | `2/19` (`10.5%`) | `2022-Q1`–`2022-Q2` (`0.25`) | `4,350` | `4,700` | **`UNAVAILABLE`** | **`UNAVAILABLE`** | `N/A` | **`UNAVAILABLE`** | **Insufficient Series** |

### Key Analytical Findings
1. **Partial-Quarter Sensitivity (`2026-Q4`):** Including partial `2026-Q4` (`"Till Nov 2026"`) materially distorts `Builder Floor` CAGRs downward by `3.26`–`3.78` percentage points in `Indirapuram` (`16.65%` → `13.39%`), `Vaishali` (`14.44%` → `10.75%`), and `Vasundhara` (`15.96%` → `12.18%`), and reduces `Mohan Nagar Flat/Apartment` CAGR by `2.97` pp (`18.93%` → `15.96%`). Excluding partial quarters from primary trend estimation is validated.
2. **Listing-Count Reliability Limitation:** Because `99acres` does not expose `listing_count` in its historical chart tooltips, observation-level reliability cannot be assessed via listing counts, and a low-listing-count sensitivity test cannot be executed.

---

## 3. Seasonality & Macroeconomic Regimes (`2022-Q1`–`2026-Q3`)

### 3.1 Quarterly Seasonality in Asking-Price QoQ Changes
Across all `142` consecutive complete-quarter `QoQ` observations (`2022-Q2`–`2026-Q3`):
- **Q1 (Jan–Mar):** `n = 29`, Mean QoQ `+3.30%`, Median `+3.67%`
- **Q2 (Apr–Jun):** `n = 41`, Mean QoQ `+4.50%`, Median `+5.03%`
- **Q3 (Jul–Sep):** `n = 42`, Mean QoQ `+5.13%`, Median `+3.83%`
- **Q4 (Oct–Dec):** `n = 30`, Mean QoQ `+4.62%`, Median `+4.05%`

Notice that `Q1` and `Q4` have fewer valid consecutive `QoQ` pairs (`29` and `30` vs `41`–`42`) due to missingness in `Pratap Vihar` and `Mohan Nagar` during `2023-Q4`, `2024-Q1`, and `2025-Q4`.

### 3.2 Macroeconomic & Market Regimes
- **2022–2023 Post-COVID Recovery & Monetary Tightening:** Asking prices across all 5 Ghaziabad localities rose rapidly despite RBI repo rate increases during 2022–2023, reflecting broad NCR post-pandemic housing demand and inflation pass-through.
- **2024–2026 Rate Plateau & NCR Mid-Segment Expansion:** Broad appreciation continued across `Indirapuram`, `Vaishali`, and `Vasundhara` (`15.86%`–`20.24%` `Flat/Apartment` CAGR), indicating strong common city/NCR-wide time effects rather than purely locality-specific drivers. Any Task 6.2/6.3 backtest must control for common time effects / market benchmarks rather than attributing broad appreciation to single local amenities.

---

## 4. Official City-Level Market Benchmarks (Strictly Separate)

City-level indices must **never** be equated to locality-level prices or pooled into locality regressions as locality observations:

| Benchmark | Geography | Index Type | Full Range (`N`) | Full-Period CAGR | Overlap Range (`2022-Q1`+) | Overlap Change (`CAGR`) |
|---|---|---|---|---:|---|---:|
| **NHB RESIDEX (`HPI@Assessment`)** | Ghaziabad (city) | `assessment_valuation` (`2017-18=100`) | `2018-Q2`–`2025-Q4` (`31`) | `6.69%` | `2022-Q1`–`2025-Q4` (`113.00` → `169.04`) | `+49.59%` (`11.34%` p.a.) |
| **NHB RESIDEX (`HPI@Market`)** | Ghaziabad (city) | `under_construction_market_survey` (`2017-18=100`) | `2018-Q2`–`2024-Q3` (`26`) | `15.77%` | `2022-Q1`–`2024-Q3` (`150.00` → `257.18`) | `+71.45%` (`24.07%` p.a.) |
| **RBI HPI (`2010-11=100`)** | Delhi (city) | `registered_housing_transactions` (`2010-11=100`) | `2010-Q2`–`2025-Q1` (`60`) | `8.77%` | `2022-Q1`–`2025-Q1` (`326.17` → `348.10`) | `+6.72%` (`2.19%` p.a.) |

---

## 5. Internal Research Charts Generated
- `backend/research/real_estate_prices/docs/charts/flat_apartment_price_trends.svg`
- `backend/research/real_estate_prices/docs/charts/builder_floor_price_trends.svg`
- `backend/research/real_estate_prices/docs/charts/cagr_comparison_by_category.svg`
- `backend/research/real_estate_prices/docs/charts/city_benchmarks_nhb_rbi.svg`

# Task 6.2 — Missingness & Data Quality Report (Internal Research)

**Date:** `2026-12-10`  
**Audit Script:** `backend/research/real_estate_prices/scripts/task6_2_market_analysis.py`  
**Audit Output:** `backend/research/real_estate_prices/data/processed/task6_2_audit_summary.json`

---

## 1. Validation & Cleaning Checks (`167` DB Rows)

| Check | Result | Notes |
|---|---|---|
| **Duplicate detection** | `0` duplicates | Unique on `(locality_name, property_category, observation_quarter)` |
| **Quarter validation** | `0` invalid quarters | All rows match `YYYY-Q[1-4]` (`2022-Q1`–`2026-Q4`) |
| **Unit & positive-price check** | `0` non-positive / invalid | All `167` rows in `₹/sqft` (`> 0`) |
| **Area-basis consistency** | `100%` consistent | All `167` rows = `Super Built up Area` |
| **Price-type consistency** | `100%` consistent | All `167` rows = `asking_price` (zero transaction mixing) |
| **Property category normalization** | `2` clean categories | `Flat/Apartment` (`94`), `Builder Floor` (`73`) |
| **Locality reconciliation** | `100%` matched | All `5` canonical localities from `validated_localities.json` |
| **Partial-period flagging** | `9` rows flagged | `2026-Q4` (`"Till Nov 2026"`): `valid_partial_quarter`; excluded from primary CAGR |
| **Listing-count validation** | Unavailable in source | `99acres` tooltips do not expose `listing_count`; preserved blank (`NULL`), never fabricated |
| **Collection-date validation** | `100%` populated | `2026-12-06` across all `167` rows |

---

## 2. Missingness Matrix (Complete Quarters `2022-Q1`–`2026-Q3`, `19` Quarters)

| Locality | `Flat/Apartment` Missing (`of 19`) | `Builder Floor` Missing (`of 19`) | Impact on Trend Estimation |
|---|---|---|---|
| **Indirapuram** | `0` (`100.0%` coverage) | `0` (`100.0%` coverage) | Full complete-quarter series |
| **Vaishali** | `0` (`100.0%` coverage) | `0` (`100.0%` coverage) | Full complete-quarter series |
| **Vasundhara** | `0` (`100.0%` coverage) | `0` (`100.0%` coverage) | Full complete-quarter series |
| **Pratap Vihar** | `3` (`2023-Q4`, `2024-Q1`, `2025-Q4`) | `9` (`2023-Q3`–`2024-Q2`, `2024-Q4`, `2025-Q1`, `2026-Q1`–`2026-Q3`) | `Flat/Apartment` usable with limitations; `Builder Floor` ends `2025-Q4` (`52.6%` coverage) |
| **Mohan Nagar** | `3` (`2023-Q4`, `2024-Q1`, `2025-Q4`) | `17` (`2022-Q3`–`2026-Q3`) | `Flat/Apartment` usable with limitations; `Builder Floor` **UNAVAILABLE** (`2/19` obs) |

No missing cells were interpolated or zero-imputed.

---

## 3. Outlier Investigation (`|QoQ| > 15%` on Consecutive Complete Quarters)

All `11` consecutive complete-quarter `QoQ` moves exceeding `15%` were investigated and **retained with flags** (none showed signs of scraping/decimal-shift errors; they reflect asking-quote volatility in thinner localities/segments):

| Locality | Category | Transition | Prev Price | Curr Price | QoQ % | Disposition |
|---|---|---|---:|---:|---:|---|
| **Pratap Vihar** | `Builder Floor` | `2025-Q2` → `2025-Q3` | `4,650` | `6,250` | `+34.41%` | Retained with flag (thin Builder Floor quotes) |
| **Pratap Vihar** | `Flat/Apartment` | `2022-Q3` → `2022-Q4` | `3,250` | `4,000` | `+23.08%` | Retained with flag |
| **Pratap Vihar** | `Flat/Apartment` | `2024-Q2` → `2024-Q3` | `4,600` | `5,550` | `+20.65%` | Retained with flag |
| **Pratap Vihar** | `Flat/Apartment` | `2025-Q1` → `2025-Q2` | `5,350` | `6,350` | `+18.69%` | Retained with flag |
| **Vasundhara** | `Builder Floor` | `2023-Q1` → `2023-Q2` | `4,850` | `5,750` | `+18.56%` | Retained with flag |
| **Vasundhara** | `Flat/Apartment` | `2023-Q2` → `2023-Q3` | `6,400` | `7,550` | `+17.97%` | Retained with flag |
| **Vaishali** | `Builder Floor` | `2025-Q4` → `2026-Q1` | `7,500` | `8,800` | `+17.33%` | Retained with flag |
| **Pratap Vihar** | `Builder Floor` | `2022-Q3` → `2022-Q4` | `3,550` | `4,150` | `+16.90%` | Retained with flag |
| **Vasundhara** | `Flat/Apartment` | `2022-Q3` → `2022-Q4` | `4,850` | `5,600` | `+15.46%` | Retained with flag |
| **Indirapuram** | `Builder Floor` | `2023-Q2` → `2023-Q3` | `5,850` | `6,750` | `+15.38%` | Retained with flag |
| **Mohan Nagar** | `Flat/Apartment` | `2025-Q2` → `2025-Q3` | `7,300` | `8,400` | `+15.07%` | Retained with flag |

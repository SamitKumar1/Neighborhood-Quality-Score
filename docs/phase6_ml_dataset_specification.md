# Phase 6 — Task 6.4: Prediction Target, Quantitative ML Feasibility & Feature Preparation

**Status:** Gate 4 Evaluated — **SUPERVISED ML MODEL FITTING DEFERRED** (`2026-12-10`)  
**Track:** Track B — Internal Research Only (`99acres_asking_prices_v1` gated)  
**Reproducible Script:** [task6_4_ml_feasibility_and_features.py](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/backend/research/real_estate_prices/scripts/task6_4_ml_feasibility_and_features.py)  
**Candidate Dataset (v1):** [task6_4_ml_candidate_dataset_v1.csv](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/backend/research/real_estate_prices/data/processed/task6_4_ml_candidate_dataset_v1.csv)  
**Feasibility JSON:** [task6_4_feasibility_audit.json](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/backend/research/real_estate_prices/data/processed/task6_4_feasibility_audit.json)

---

## 1. Target Specification & Benchmark Baseline

- **Primary Forecast Horizon:** `4` quarters forward (`t -> t+4`). An `8`-quarter horizon is excluded because it would leave even fewer valid windows across a `19`-quarter complete series.
- **Primary Target (Benchmark-Relative Excess Appreciation):**
  $$\text{ExcessAppreciation}_{l,t \rightarrow t+4} = \text{Appreciation}_{l,t \rightarrow t+4} - \text{BenchmarkAppreciation}_{t \rightarrow t+4}$$
  where $\text{Appreciation}_{l,t \rightarrow t+4} = \left(\frac{P_{l,t+4}}{P_{l,t}} - 1\right) \times 100$ (asking price, `Super Built up Area`, single property category) and $\text{BenchmarkAppreciation}_{t \rightarrow t+4}$ is `NHB RESIDEX Ghaziabad (HPI@Assessment)` (`2017-18=100`, available `2018-Q2`–`2025-Q4`). Because `NHB HPI@Assessment` ends in `2025-Q4`, excess `4Q` targets can only start up to `t = 2024-Q4` (`12` possible starting quarters).
- **Mandatory Benchmark Baseline:**
  $$\widehat{\text{ExcessAppreciation}}_{l,t \rightarrow t+4} = 0$$
  Equivalent to predicting that every locality follows Ghaziabad's city-level benchmark appreciation. Any future ML model must outperform this zero-excess baseline before being considered useful.

---

## 2. Quantitative ML Eligibility Thresholds & Gate 4 Audit (`2026-12-10`)

Pre-committed thresholds (recorded in `docs/decisions.md` dated `2026-12-10`) evaluated against complete quarters `2022-Q1`–`2026-Q3` (`19` complete quarters; `2026-Q4` partial `"Till Nov 2026"` excluded):

| Requirement | Pre-Committed Threshold | `Flat/Apartment` | `Builder Floor` | Status |
|---|---:|---:|---:|---|
| Usable locality-quarter observations before target construction | `>= 200` | `89` | `69` | **FAIL** *(even combined `158 < 200`)* |
| Distinct eligible localities | `>= 10` | `5` | `5` | **FAIL** |
| Distinct consecutive complete quarters | `>= 20` | `19` | `19` | **FAIL** |
| Maximum missing share in eligible panel (`5 × 19 = 95` cells) | `<= 20%` | `6.32%` | `27.37%` | `Flat` PASS / `Builder` **FAIL** |
| Non-overlapping `4Q` excess target windows (`NHB`-aligned) | `>= 50` | `15` | `11` | **FAIL** *(raw 4Q: `20` / `14`)* |
| Minimum non-overlapping target windows per locality | `>= 3` | `3` | `0` *(Mohan Nagar)* | `Flat` PASS / `Builder` **FAIL** |
| Localities represented in non-overlapping target set | `>= 10` | `5` | `4` | **FAIL** |
| **Gate 4 Overall Decision** | **All 7 Pass** | **FAIL (`5/7` failed)** | **FAIL (`7/7` failed)** | **ML MODEL FITTING DEFERRED** |

**Automatic Deferral Rule Enforced:** Because multiple pre-committed Gate 4 thresholds fail, **supervised ML model fitting (including Ridge and XGBoost) is deferred**. No model fitting or hyperparameter tuning was performed.

---

## 3. Effective Sample Size & Overlapping Target Report

Consecutive `4Q` forward windows (`t -> t+4` vs `t+1 -> t+5`) share `3` of `4` outcome quarters:
- **`Flat/Apartment`:** `89` complete locality-quarter observations → `65` overlapping raw `4Q` targets (`~16.25` naive `N/4`) and **`50` overlapping `NHB`-aligned excess `4Q` targets** (`~12.50` naive `N/4`). Under strict chronological non-overlapping packing (`t_next >= t + 4`), there are **`15` independent excess `4Q` windows** (`3` per locality × `5` localities) and `20` raw `4Q` windows (`4` per locality).
- **`Builder Floor`:** `69` complete observations → `48` overlapping raw `4Q` targets and **`39` overlapping excess `4Q` targets** (`~9.75` naive `N/4`). Non-overlapping excess `4Q` windows = **`11`** (`Indirapuram` `3`, `Vaishali` `3`, `Vasundhara` `3`, `Pratap Vihar` `2`, `Mohan Nagar` `0`).

---

## 4. Validation Design Specification (For Future Re-Evaluation If Thresholds Pass)

Should a future data expansion satisfy all 7 Gate 4 thresholds:
1. **Chronological Train/Validation/Test Splits** with a mandatory **embargo gap of `>= 4` quarters** between the latest training target start and the earliest test feature date, preventing outcome-period overlap.
2. **Leave-One-Locality-Out (LOLO) Cross-Validation** to test geographic generalization across unseen localities, ensuring held-out locality rows never inform scaling, imputation, or feature selection.
3. **Strict Exclusion of Locality Identifiers:** `locality_id`, `locality_name`, coordinates, and one-hot locality encodings are barred from model inputs (`meta_*` columns only).

---

## 5. Candidate Feature Dictionary & Infrastructure Feature-Variance Audit

### 5.1 Feature Dictionary (`task6_4_ml_candidate_dataset_v1.csv`)
| Column | Role | Availability / Leakage Rule | Description |
|---|---|---|---|
| `meta_quarter`, `meta_property_category`, `meta_locality_excluded_from_features` | Metadata only | **Excluded from features** | Audit & split keys only |
| `feat_price_per_sqft_t` | Market feature | Available at `t` | Asking price (`₹/sqft`, Super Built-up) at prediction quarter `t` |
| `feat_lag1_qoq_pct` | Market feature | Uses `t-1 -> t` only | Trailing 1-quarter asking-price change (`%`) |
| `feat_lag4_yoy_pct` | Market feature | Uses `t-4 -> t` only | Trailing 4-quarter asking-price change (`%`) |
| `feat_nhb_lag4_yoy_pct` | Market context | Uses `t-4 -> t` only | Trailing 4-quarter `NHB RESIDEX HPI@Assessment` change (`%`) |
| `feat_op_corridors_le_2km_t` | Infrastructure | Point-in-time (`actual_completion_date <= quarter_end(t)`) | Count of operational corridors `<= 2.0 km` at quarter `t` |
| `feat_infra04_operational_le_2km_t` | Infrastructure | Point-in-time (`2023-10-20 <= quarter_end(t)`) | Binary indicator whether `INFRA-04` (RRTS Priority) is operational & `<= 2.0 km` |
| `target_raw_4q_pct`, `target_nhb_4q_pct`, `target_excess_4q_pp` | Targets | Future `t -> t+4` | `4Q` forward locality, benchmark, and excess appreciation |

### 5.2 Infrastructure Feature-Variance Check (`Flat/Apartment`, `N = 89`)
- `feat_op_corridors_le_2km_t`: `89/89` (`100.0%`) non-zero (`min = 1`, `max = 4`, `std = 0.8662`), driven almost entirely by **static pre-2022 corridors** (`INFRA-01`, `02`, `03`, `06`, `07`) that act as locality proxies rather than time-varying milestones.
- `feat_infra04_operational_le_2km_t`: `21/89` (`23.6%`) non-zero (`min = 0`, `max = 1`, `std = 0.4270`) — varies only in `Vasundhara` and `Mohan Nagar` after `2023-Q4`.
- **Variance Verdict:** Because `feat_op_corridors_le_2km_t` is nearly static within locality (acting as a forbidden locality proxy) and `INFRA-04` is the sole mid-window operational milestone across only `2` exposed localities, **infrastructure features lack sufficient independent cross-locality & temporal variation** for supervised ML and are kept in the separate Task 6.3 backtest.

---

## 6. Leakage Audit
- **Point-in-time milestone enforcement:** `actual_completion_date <= quarter_end(t)` prevents future operational dates (`INFRA-04` `2023-10-20`, `INFRA-05` `2026-02-22`) from leaking into earlier quarters.
- **No Phase 5 inputs:** Zero Phase 5 Current Quality Scores, domain scores, weights, or Future Infrastructure assessments appear in `task6_4_ml_candidate_dataset_v1.csv`.
- **No locality identifiers in features:** All `feat_*` columns are strictly non-identifying.
- **No future prices in features:** Future prices (`t+4`) appear only in `target_*` columns.

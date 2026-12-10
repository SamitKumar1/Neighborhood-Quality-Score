# Task 6.5 — Baseline Evaluation & Documented ML Deferral Report

**Status:** Gate 5 Evaluated — **ML Deferred (`Gate 4 Failed`); No Numerical Outlook Published**  
**Date:** `2026-12-10`  
**Track:** Track B — Internal Research Only (`Experimental / Research Appendix`)  
**Reproducible Script:** [task6_5_baseline_evaluation.py](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/backend/research/real_estate_prices/scripts/task6_5_baseline_evaluation.py)  
**Results JSON:** [task6_5_baseline_results.json](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/backend/research/real_estate_prices/data/processed/task6_5_baseline_results.json)

---

## 1. Eligibility & Model-Fitting Decisions

- **Gate 4 Prerequisite:** **FAILED** in Task 6.4 (`Flat/Apartment` failed `5/7` thresholds; `Builder Floor` failed `7/7` thresholds).
- **Ridge Regression:** **DEFERRED** under the Task 6.4 automatic deferral rule.
- **Optional XGBoost & SHAP:** **INELIGIBLE / NOT ATTEMPTED** (requires Gate 4 pass, valid Ridge reference, adequate feature variance, and `>= 10%` MAE improvement over Ridge). No XGBoost model was trained and no SHAP outputs were generated.
- **Publication Classification:** **`Experimental / Research Appendix`** — **no predictive model or numerical outlook is published** publicly or internally.

---

## 2. Simple Baseline Evaluation (Non-Overlapping `4Q` Excess Targets, `Flat/Apartment`)

Evaluated on the `15` strictly non-overlapping `4Q` excess appreciation windows (`NHB RESIDEX Ghaziabad HPI@Assessment` aligned, `3` windows × `5` localities).

### 2.1 Chronological Evaluation
| Split | Baseline | Eval `N` | MAE (`pp`) | RMSE (`pp`) | Directional Acc. |
|---|---|---:|---:|---:|---:|
| **Train `W1` (`2022-Q1`, `n=5`) → Test `W2+W3`** | `1. Benchmark-appreciation (= 0)` | `10` | `13.816` | `16.448` | `0.0%` |
| **Train `W1` (`2022-Q1`, `n=5`) → Test `W2+W3`** | `2. Naive persistence` | `10` | `17.937` | `21.088` | `40.0%` |
| **Train `W1` (`2022-Q1`, `n=5`) → Test `W2+W3`** | `3. Historical mean (+1.928 pp)` | `10` | `13.044` | `15.595` | `70.0%` |
| **Strict `>=4Q` Embargo: `W1` → Test `W3` only** | `1. Benchmark-appreciation (= 0)` | `5` | `17.677` | `20.498` | `0.0%` |
| **Strict `>=4Q` Embargo: `W1` → Test `W3` only** | `2. Naive persistence` | `5` | `21.234` | `25.549` | `40.0%` |
| **Strict `>=4Q` Embargo: `W1` → Test `W3` only** | `3. Historical mean (+1.928 pp)` | `5` | `17.292` | `19.453` | `60.0%` |

*Note:* Directional accuracy for `Benchmark-appreciation (= 0)` is `0.0%` because `0` has no positive/negative sign and none of the `10` realized excess returns equalled exactly `0.000`.

### 2.2 Leave-One-Locality-Out (LOLO) Evaluation (`N = 15` Non-Overlapping Windows)
Overall LOLO: `Benchmark-appreciation (= 0)` achieves `MAE = 12.876 pp` (`RMSE = 15.923 pp`), while `Historical-mean LOLO` achieves `MAE = 12.638 pp` (`RMSE = 15.051 pp`, `66.7%` directional accuracy). Across individual localities (`n = 3` windows each), `Historical-mean LOLO` has **higher (worse) MAE** than the zero-excess benchmark in `3` of `5` localities:
- **Indirapuram:** Zero `12.073` vs Hist. Mean `7.580 pp`
- **Mohan Nagar:** Zero `14.895` vs Hist. Mean `16.901 pp` *(worse)*
- **Pratap Vihar:** Zero `17.323` vs Hist. Mean `17.939 pp` *(worse)*
- **Vaishali:** Zero `5.791` vs Hist. Mean `8.279 pp` *(worse)*
- **Vasundhara:** Zero `14.296` vs Hist. Mean `12.491 pp`

---

## 3. Uncertainty & Gate 5 Conclusion

- **Uncertainty Reporting:** With only `5` localities and `5`–`15` non-overlapping `4Q` target windows, block-bootstrap or empirical residual intervals would be statistically unstable and misleading. Per Task 6.5 Section E, **no numerical outlook is published**.
- **Gate 5 Outcome (Outcomes 4 & 5):** ML (Ridge & XGBoost) is formally deferred due to Gate 4 failure, and no predictive model is published. Any future modelling requires expanded, rights-cleared locality-quarter data satisfying all Gate 4 thresholds.

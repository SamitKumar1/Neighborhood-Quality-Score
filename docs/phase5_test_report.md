# Phase 5 — Scoring & Assessment Test Report

**Date:** `2026-12-10`  
**Methodology Version:** `v0.1-frozen` (`config/scoring_spec_v0_1.json`)  
**Backend Suite Result:** **`59 passed, 5 warnings in 84.19s`** (`cd backend && ./venv/bin/pytest -q`)  
**Frontend Build & Lint Result:** **`tsc -b && vite build` (`✓ 110 modules transformed`, `886ms`) & `eslint .` exited `0`**

---

## 1. Test Coverage Matrix (Task 5.6 Part G)

| Verification Area | Test Suite / Script | Key Assertions Verified | Status |
|---|---|---|---|
| **Indicator Eligibility & Config** | `tests/scoring/test_current_quality_engine.py` | Domain weights sum `1.0`; `7` V1 indicators across `5` domains; `IND-WAT-01`, `IND-PWR-01`, `IND-CRM-01`, `IND-FUT-01`, `IND-PRC-01` rejected as scoring inputs. | **PASS** |
| **Determinism & 5-Locality Evaluation** | `tests/scoring/test_current_quality_engine.py` | All `5` localities produce reproducible scores & ranges (`Vaishali 64 [60–71]`, `Vasundhara 57 [55–63]`, `Indirapuram 56 [52–63]`, `Mohan Nagar 53 [46–58]`, `Pratap Vihar 44 [39–50]`). | **PASS** |
| **Missingness, Coverage & Suppression** | `tests/scoring/test_current_quality_engine.py` | Mandatory domain failure (`AQI`, `Green`) -> `SCORE_SUPPRESSED`; `> 10 km` AQI / `unknown` coord -> `SCORE_SUPPRESSED`; single non-mandatory domain drop (`EDU`) -> proportional renormalization (`1/0.85x`) + `SCORE_AVAILABLE_WITH_LIMITATIONS`; `2` non-mandatory domains missing (`3/5`) -> `SCORE_SUPPRESSED`. | **PASS** |
| **Temporal & Staleness Gates** | `tests/scoring/test_current_quality_engine.py` | `120d` AQI age (`91–180d`) triggers `STALE_WINDOW` limitation; `210d` (`> 180d`) suppresses AQI & overall score; `observed_date > score_as_of_date` excluded. | **PASS** |
| **Golden-Value Recomputation (`Vasundhara`)** | `tests/scoring/test_current_quality_engine.py`, `docs/phase5_golden_value_vasundhara.xlsx` | Live OpenXML Excel formulas (`=EXP(...)`, `=SUM(...)`, `=AVERAGE(...)`, `=ROUND(...)`) match `CurrentQualityScoringEngine` within `<= 1e-4` (`57.2840` exact / `57` rounded; `0.0000` diff across all `5` domains). | **PASS** |
| **Sensitivity & Ranking Stability** | `tests/scoring/test_sensitivity_and_uncertainty.py` | `14` comparable scenarios + `3` drop-domain renormalization scenarios; `Vaishali` `#1` (`14/14`), `Pratap Vihar` `#5` (`14/14`), `Vasundhara` & `Indirapuram` swap `#2/#3`. | **PASS** |
| **Mohan Nagar Jitter (`N = 500`, `seed = 42`)** | `tests/scoring/test_sensitivity_and_uncertainty.py` | Reproducible `1.0 km` PostGIS WGS84 perturbation yields `[48.04–55.50]` (`spread 7.46`, `IND-EDU-01` `21.86`-pt spread), confirming `SCORE_AVAILABLE_WITH_LIMITATIONS`. | **PASS** |
| **Future Infrastructure Gate & Deduplication** | `tests/scoring/test_future_infrastructure_assessment.py` | `INFRA-01..07` excluded; `2` unique proposed projects (`0` duplicates, `0` geometries); gate fails (`2 < 10`); numerical score suppressed; categorical summaries returned. | **PASS** |
| **DB Persistence & Version Preservation** | `tests/scoring/test_phase5_integration_e2e.py` | `10` `v0.1-frozen` `score_snapshots` (`5` Current + `5` Future) persisted; inserting `v0.2-test-nonoverwrite` preserves `v0.1-frozen` intact. | **PASS** |
| **FastAPI & Non-Leakage Integrity** | `tests/scoring/test_phase5_integration_e2e.py`, `tests/api/test_api_v1.py` | All Task 5.6 endpoints (`/api/v1/scores/current-quality/{id}`, `/breakdown`, `/history`, `/api/v1/scores/future-infrastructure/{id}`, `/api/v1/scoring/methodology`, `/api/v1/scoring/coverage/{id}`) pass; zero restricted `99acres` exposure. | **PASS** |
| **Frontend Build & ESLint** | `cd frontend && npm run build && npm run lint` | `110` modules transformed, TypeScript strict build + Vite bundle + ESLint clean (`0` errors). | **PASS** |

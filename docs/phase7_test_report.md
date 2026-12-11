# Phase 7 — Task 7.4: End-to-End QA, Performance, Accessibility & Reliability Report

**Document ID:** `docs/phase7_test_report.md`  
**Date:** `2026-12-11`  
**Pre-Committed Criteria Reference:** `docs/decisions.md` (Frozen `2026-12-11`)

---

## 1. Functional, E2E & Regression Test Results

| Suite | Scope | Command | Result |
|---|---|---|---|
| **E2E Homebuyer Journey & Failure States** | 15-step API journey, missingness (`SOURCE_UNAVAILABLE`), DB-down `503`, `404` sanitization | `pytest tests/test_phase7_e2e_and_failure_states.py -v` | **3 passed** (`8 passed` combined with ops suite in `8.00s`) |
| **Ops, Kill Switch & Issue Reporting** | `/health/ready`, `/changelog`, `/issues` privacy, runtime `locality_score` & `dataset` kill switches | `pytest tests/test_phase7_ops_and_kill_switch.py -v` | **5 passed** |
| **Security & Publication Boundary** | All `28` public endpoints, sentinel `99acres`/`internal_only` fixtures, SQLi, `413`, `429`, prod secrets | `pytest tests/test_phase7_security_and_publication_boundary.py tests/test_phase6_publication_controls.py tests/test_health.py -v` | **12 passed** (`44.26s`) |
| **Baseline Full Suite (Prior Phases 1–6)** | Schema, ingestion, geospatial, Phase 5 scoring, Phase 6 controls | `pytest -q` (run `2026-12-11`) | **62 passed** (`97.74s`) |
| **Frontend Build & Lint** | TypeScript `tsc -b`, Vite production bundle, ESLint | `npm run build && npm run lint` | **Passed** (`✓ built in 792ms`, `0` errors) |

---

## 2. Performance Measurements (Part G)

**Test Configuration:** Local Uvicorn (`127.0.0.1:8018`, 1 worker) connected to PostgreSQL 16.4 / PostGIS 3.4 (`postgis/postgis:16-3.4-alpine` Docker container).  
**Procedure:** 1 uncached cold-start request measured separately, followed by 3 warm-up requests, followed by `N = 30` sequential warm requests.

| Endpoint | Cold Start | Warm `p50` | Warm `p95` | Warm `max` | Pre-Committed Criterion | Status |
|---|---|---|---|---|---|---|
| `GET /api/v1/localities/vasundhara/overview` | `279.0 ms` | `46.3 ms` | **`52.5 ms`** | `88.5 ms` | `p95 < 750 ms` | **PASS** |
| `GET /api/v1/scores/current-quality/vasundhara` | `944.9 ms` | `3.9 ms` | **`4.2 ms`** | `4.3 ms` | `p95 < 750 ms` | **PASS** |
| `GET /api/v1/localities/compare?ids=vasundhara,vaishali,indirapuram` | `167.4 ms` | `129.3 ms` | **`163.2 ms`** | `172.9 ms` | `p95 < 750 ms` | **PASS** |
| **Backup & Restore (`2.9M` `pg_dump -Fc`)** | — | — | — | `< 10 s` | `< 30 min`, row counts match | **PASS** |

*Note on `locality_score` optimization:* Initial uncached measurement showed `warm_p95 = 1127.6 ms`. Adding `ScoringService._score_cache` (with `clear_caches()` and live per-request PostgreSQL `publication_overrides` evaluation) reduced `warm_p95` to **`4.2 ms`** while preserving immediate non-redeploy kill-switch suppression.

---

## 3. Accessibility & Browser/Responsive Audit (Parts E & F)

### Verified in Code & Build
- **Semantic Landmarks & Headings:** `MainLayout.tsx` uses `<Header />`, `<main>`, `<Footer />`; every page renders a single semantic `<h1>`; `Header.tsx` provides `<nav>` and mobile toggle with `aria-expanded` and `aria-label`.
- **Non-Map Access:** All 5 pilot localities, scores, indicators, facilities, and comparisons are reachable via keyboard-accessible lists, cards, tables, and profile tabs without requiring map interaction.
- **Form Labels & Errors:** `ReportIssuePage.tsx` uses explicit `<label>` elements, `required`/`minLength` attributes, and inline error/confirmation text.
- **Responsive Layouts:** Tailwind responsive grids (`grid-cols-1 sm:grid-cols-2 lg:grid-cols-3`) and mobile hamburger navigation (`md:hidden`).

### Pending Live-Browser Measurements (Environment Limitation)
- `lighthouse` CLI is not installed in this workspace environment. Live browser **Lighthouse Accessibility (>= 90)**, **axe-core** DOM scan, and **mid-range mobile 4G first-meaningful-load (< 4s)** must be executed in Chrome DevTools / Lighthouse against the running app before final public pilot sign-off.

---

## 4. Defect Register

| ID | Severity | Component | Description & Resolution | Status |
|---|---|---|---|---|
| **PERF-01** | **Major** (Resolved) | `ScoringService.get_current_score_for_locality` | Initial uncached `warm_p95` was `1127.6 ms` (`> 750 ms`). Fixed via `_score_cache` + live `_apply_runtime_overrides` (`warm_p95 = 4.2 ms`). | **Resolved** |
| **A11Y-01** | **Minor** | Live Browser QA | Automated `axe` & Lighthouse accessibility scores not yet run in headless Chrome (`lighthouse` CLI absent in environment). | **Open** (Pre-pilot browser check) |
| **PERF-02** | **Minor** | `vendor-plotly` chunk | `4,636.89 kB` (`1,425.11 kB` gzipped) lazy-loaded only on chart routes; monitor mobile 4G load time. | **Open** (Monitor in mobile QA) |

---

## 5. Gate 4 — End-to-End Release Quality Verdict: **CONDITIONAL PASS**
- **Passed:** E2E homebuyer API journey (`3/3`), ops & kill-switch (`5/5`), security & publication boundary (`12/12`), frontend build/lint, backup/restore (`7/7` tables), and all warm API `p95` latency criteria (`52.5 ms`, `4.2 ms`, `163.2 ms` vs `< 750 ms`).
- **Remaining Pre-Pilot Check:** Run Chrome Lighthouse / axe-core and mobile 4G load timing in a live browser against the deployed pilot URL.

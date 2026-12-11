# Phase 9 — Task 9.1: Repository Security & Data Leakage Audit

**Document ID:** `docs/phase9_repository_security_and_leakage_audit.md`  
**Date:** `2026-12-11`  

---

## 1. D1 — Secrets & Credentials Scan

- **Scanner Used:** Custom Python regex scanner across all `git ls-files` and full `git log -p --all` (Note: `gitleaks` and `trufflehog` are not installed in this environment; recommend running `gitleaks` in CI/local prior to any public repository publication).
- **Results:**
  - `WORKING_TREE_SECRET_HITS`: **`0`**
  - `GIT_HISTORY_SECRET_HITS`: **`0`**
  - `.env` is gitignored and not tracked in Git (`git ls-files` confirmed). `.env.example` contains placeholder values only.

---

## 2. D2 — Restricted Data & Personal Information Audit

- **Tracked Files Check (`git ls-files`):**
  - **Finding (Track B Internal Research in Working Repo):** `backend/research/real_estate_prices/data/interim/99acres_*.csv` (`5` files) and `backend/logs/ingestion/property_prices_99acres_*.json` (`4` files) are tracked in this internal working repository.
  - **Required Control for Public Distribution:** Any public Git mirror/archive or public seeded database snapshot **must exclude** `backend/research/real_estate_prices/`, `backend/logs/ingestion/*99acres*`, `property_price_observations`, and `up_circle_rates_ghaziabad_v1` (via clean public export or `git filter-repo` on a separate public repo).
- **Personal Information:** Zero PII found in source code, fixtures, or public APIs (`DataIssueReport.optional_contact` is withheld from `GET /api/v1/issues`).

---

## 3. D3 — Query-Level Database Eligibility Verification

Executed directly against `neighbourhood_score` PostgreSQL 16.4:
- `public_property_price_observations` SQL view count: **`0`** rows (while internal `property_price_observations` holds `167` gated `99acres` rows).
- Restricted `source_datasets` (`2` total): `99acres_asking_prices_v1` (`gated_pending_licensing`), `up_circle_rates_ghaziabad_v1` (`internal_only`).
- `docs/generated/phase9_evidence_inventory.json` generated with **`0` audit warnings** (`16` public datasets, `2` restricted datasets, `5` canonical localities, `10` `v0.1-frozen` snapshots).

---

## 4. D4 — Publication-Boundary Regression
- Phase 6–8 automated suite (`22/22` tests, including sentinel `99acres` & `internal_only` DB fixtures across all `28` public `/api/v1/*` endpoints) **PASS**.

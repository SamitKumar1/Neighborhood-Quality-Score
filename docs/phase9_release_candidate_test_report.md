# Phase 9 — Task 9.2: Final Release-Candidate Test Report

**Document ID:** `docs/phase9_release_candidate_test_report.md`  
**Date:** `2026-12-11`  
**Base Commit:** `00990cf`  
**Environment:** macOS (Apple Silicon), Python 3.13.15, PostgreSQL 16.4 + PostGIS 3.4 (`postgis/postgis:16-3.4-alpine`), Node 22 / Vite 8.4.0

---

## 1. Automated Technical Verification Results

| Check | Command | Result |
|---|---|---|
| **RC Regression Suite (Phases 6–8)** | `pytest tests/test_phase8_golden_regression_and_anchors.py tests/test_phase7_security_and_publication_boundary.py tests/test_phase7_ops_and_kill_switch.py tests/test_phase7_e2e_and_failure_states.py tests/test_phase6_publication_controls.py tests/test_health.py -q` | **`22 passed, 1 warning in 64.99s`** |
| **Frontend Type-Check & Prod Build** | `cd frontend && npm run build` (`tsc -b && vite build`) | **Passed** (`✓ 113 modules transformed`, `825ms`) |
| **Frontend Linter** | `cd frontend && npm run lint` | **Passed** (`0` errors) |
| **Alembic Migrations** | `alembic current` | **`e1a2b3c4d5e6 (head)`** |
| **Evidence Inventory Generator** | `python3 scripts/generate_evidence_inventory.py` | **Passed** (`0` warnings) |
| **Static / Read-Only Fallback Export** | `python3 scripts/export_static_fallback.py` | **Passed** (`static_fallback/index.html` + `288,050` bytes `public_snapshot.json`, zero forbidden observation fields) |
| **Backup & Restore Verification** | `scripts/backup_db.sh` + `scripts/restore_verify_db.sh` (Phase 7) | **Passed** (`2.9M` dump, `7/7` table counts matched) |
| **Warm API Latency (`p95 < 750 ms`)** | Live Uvicorn benchmark (Phase 7) | **Passed** (Overview `52.5 ms`, Score `4.2 ms`, Compare `163.2 ms`) |

---

## 2. Gate 2 — Release Candidate, Security, Deployment & Reproducibility Status

- **Technical, Security, Golden Regression, Licence & Static Fallback Checks:** **PASS**
- **Remaining External/Human Requirements Before Full Gate 2 Closure:**
  1. Independent cold-start reproduction test (`docs/phase9_cold_start_reproduction.md` — `PENDING_INDEPENDENT_TESTER`).
  2. Outside mentor/senior methodology wording review (`docs/phase9_external_review.md` — `PENDING_EXTERNAL_REVIEWER`).
  3. Live cloud VPS/HTTPS deployment & tagged GitHub release creation after final commit.

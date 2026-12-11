# Phase 7 — Task 7.3: Backup, Restoration & Gate 3 Operations Report

**Document ID:** `docs/phase7_backup_restore_report.md`  
**Date:** `2026-12-11`  

---

## 1. Backup Strategy & Access Controls

| Parameter | Configuration |
|---|---|
| **Frequency** | Daily automated `pg_dump -Fc` (custom compressed format) via cron / systemd timer + pre-migration manual snapshot |
| **Retention** | 14 daily snapshots + 4 weekly snapshots for the 3-month pilot |
| **Storage Location** | Off-instance encrypted object storage / private backup volume (never committed to Git or exposed via HTTP) |
| **Access Restrictions** | Restricted to infrastructure operators with SSH/IAM access; database port `5432` is bound to internal Docker network only in `docker-compose.prod.yml` |
| **Scripts** | `scripts/backup_db.sh` and `scripts/restore_verify_db.sh` |

---

## 2. Restoration Procedure & Observed Test Results (`2026-12-11`)

Executed `./scripts/backup_db.sh` against the live `neighbourhood_score` PostgreSQL 16.4 / PostGIS 3.4 database and restored into an isolated test database `neighbourhood_score_restore_test` via `./scripts/restore_verify_db.sh`:

- **Backup Artifact Size:** `2.9M` (`pg_dump -Fc`)
- **Row-Count Verification:**

| Table | Source Count | Restored Count | Status |
|---|---|---|---|
| `localities` | `5` | `5` | Match |
| `source_datasets` | `18` | `18` | Match |
| `aqi_observations` | `68054` | `68054` | Match |
| `score_snapshots` | `10` | `10` | Match |
| `market_benchmarks` | `117` | `117` | Match |
| `infrastructure_projects` | `9` | `9` | Match |
| `data_changelog_entries` | `1` | `1` | Match |

- **Result:** `Restore verification PASSED.` (Test database dropped cleanly on exit.)

---

## 3. Gate 3 — Deployment & Recoverability Status

- **Hosting & Architecture Decisions:** Documented in `docs/phase7_hosting_decision.md`.
- **Production Packaging & CI/CD:** `backend/Dockerfile`, `frontend/Dockerfile`, `frontend/nginx.conf`, `docker-compose.prod.yml`, pinned `backend/requirements.txt`, and `.github/workflows/ci.yml` (automated tests/build on push + `workflow_dispatch` manual approval gate).
- **Runtime Kill Switch (No Redeploy):** `publication_overrides` table (`e1a2b3c4d5e6`) + `PublicationPolicy` + `ScoringService` + `backend/app/ops_cli.py`, verified by `5/5` tests in `tests/test_phase7_ops_and_kill_switch.py`.
- **Versioning & Issue Reporting:** `/api/v1/changelog`, `/api/v1/issues`, and React `/changelog` + `/report-issue` pages verified.
- **Backup & Restoration:** Live `2.9M` backup restored and verified (`7/7` tables matched).
- **Live Cloud Deployment Note:** Production containers and configuration are ready; live external VPS/DNS provisioning awaits operator cloud credentials and manual deployment approval.

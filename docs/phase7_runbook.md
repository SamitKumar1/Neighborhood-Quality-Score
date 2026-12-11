# Phase 7 — Task 7.5: Operational Runbook & Corrections Note

**Document ID:** `docs/phase7_runbook.md`  
**Date:** `2026-12-11`  
**Stack:** `docker-compose.prod.yml` (`db` PostGIS 16, `backend` FastAPI/Uvicorn, `frontend` Nginx) + `backend/app/ops_cli.py` + `scripts/`

---

## 1. Operational Procedures

### 1.1 Restart Application / Services
```bash
docker compose -f docker-compose.prod.yml restart backend frontend
# Verify health & DB readiness:
python3 scripts/health_monitor.py --base-url https://<pilot-domain>/api/v1
```

### 1.2 Redeploy a Previously Approved Version
```bash
git fetch origin && git checkout <approved-tag-or-commit>
docker compose -f docker-compose.prod.yml build backend frontend
docker compose -f docker-compose.prod.yml up -d --no-deps backend frontend
python3 scripts/health_monitor.py --base-url https://<pilot-domain>/api/v1
```
*(Or trigger the manual `workflow_dispatch` job in `.github/workflows/ci.yml` after CI passes.)*

### 1.3 Restore the Database from Backup
```bash
# Always verify restore into a separate test DB first:
./scripts/restore_verify_db.sh /path/to/neighbourhood_score_YYYYMMDDTHHMMSSZ.dump

# To restore production after stopping backend writes:
docker compose -f docker-compose.prod.yml stop backend
docker exec -i neighborhood-quality-score-db-1 pg_restore -U "$POSTGRES_USER" -d "$POSTGRES_DB" --clean --if-exists --no-owner --no-privileges < /path/to/backup.dump
docker compose -f docker-compose.prod.yml start backend
```

### 1.4 Roll Back a Failed Deployment or Publication
1. **Code/Container Rollback:** Check out the previous approved Git commit (`git checkout <prev-commit>`) and rebuild/restart `backend` and `frontend` (`Section 1.2`).
2. **Migration Rollback (only if a schema migration caused the failure):**
   ```bash
   docker compose -f docker-compose.prod.yml exec backend alembic downgrade -1
   ```
3. **Publication Rollback:** If bad data was published, immediately suppress the affected locality, indicator, or dataset (`Section 1.5`) without waiting for a redeploy.

### 1.5 Unpublish / Suppress a Locality Score, Indicator, or Dataset (No Redeployment)
```bash
# Suppress an entire locality score:
docker compose -f docker-compose.prod.yml exec backend python -m app.ops_cli suppress \
  --type locality_score --code mohan-nagar --reason "Temporarily withheld pending coordinate verification"

# Suppress a single indicator (globally or for one locality):
docker compose -f docker-compose.prod.yml exec backend python -m app.ops_cli suppress \
  --type indicator --code IND-AQI-01 --locality pratap-vihar --reason "Station data anomaly under review"

# Suppress an entire dataset:
docker compose -f docker-compose.prod.yml exec backend python -m app.ops_cli suppress \
  --type dataset --code nhb_residex_ghaziabad_v1 --reason "Pending index revision"

# Lift suppression once resolved:
docker compose -f docker-compose.prod.yml exec backend python -m app.ops_cli unsuppress \
  --type locality_score --code mohan-nagar
```

---

## 2. Corrections & Incident Note (Shared Two-Developer Ownership)

- **Ownership & Triage:** Both developers share responsibility for checking `/report-issue` submissions (`GET /api/v1/issues`) and `scripts/health_monitor.py` alerts during the pilot.
- **Severity Classification:**
  - **Blocker:** App unavailable, restricted `99acres`/`internal_only` data exposed, or materially unsafe/incorrect score published.
  - **Major:** Key feature or dataset broken, stale, or misleading.
  - **Minor:** Non-critical visual, copy, or usability issue.
- **Immediate Suppression:** Any **Blocker** involving restricted-data exposure or a materially incorrect score is suppressed **immediately** via `python -m app.ops_cli suppress` (effective on the next request without redeployment).
- **Review, Versioning & Disclosure:** Verified corrections are applied in PostgreSQL, checked via `python -m app.ops_cli check-quality`, recorded as a new versioned entry (`python -m app.ops_cli add-changelog --version ...`) visible on `/changelog`, and closed on the public issue tracker (`python -m app.ops_cli resolve-issue --code NQS-ISS-... --status resolved --note "..."`).

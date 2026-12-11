# Phase 9 — Task 9.2: Deployment, Handover & Link-Rot Protection

**Document ID:** `docs/phase9_deployment_and_handover.md`  
**Date:** `2026-12-11`  

---

## 1. Eight-Point Operational Handover Runbook

1. **Start Application (Local / Production Container):**
   - Local: `./scripts/demo_local.sh`, then `uvicorn app.main:app --host 127.0.0.1 --port 8000` and `npm run dev`.
   - Prod Container: `docker compose -f docker-compose.prod.yml up -d`.
2. **Restart or Redeploy:**
   - `docker compose -f docker-compose.prod.yml restart backend frontend`
   - Redeploy approved tag: `git checkout <tag> && docker compose -f docker-compose.prod.yml up -d --build backend frontend`.
3. **Restore Database Backup:**
   - Verify first: `./scripts/restore_verify_db.sh <backup.dump>`
   - Restore prod: stop `backend`, run `pg_restore --clean --if-exists --no-owner --no-privileges`, start `backend`.
4. **Roll Back a Release:**
   - `git checkout <prev-approved-commit>` and rebuild/restart; run `alembic downgrade -1` only if a schema migration must be reverted.
5. **Suppress a Locality, Indicator, or Dataset (No Redeployment):**
   - `python -m app.ops_cli suppress --type <locality_score|indicator|dataset> --code <code> --reason "<reason>"`
6. **Process Reported Data Issues:**
   - Inspect `GET /api/v1/issues` (acknowledge within `5 working days`), triage severity, and close via `python -m app.ops_cli resolve-issue --code NQS-ISS-... --status resolved --note "..."`.
7. **Update the Public Changelog:**
   - `python -m app.ops_cli add-changelog --version <ver> --scope "<scope>" --change-type "<type>" --description "<desc>" --reason "<reason>"`
8. **Switch to Archived Mode (Static / Read-Only Fallback):**
   - Regenerate static fallback (`backend/venv/bin/python3 scripts/export_static_fallback.py`), stop live `backend`/`db` containers, serve `static_fallback/` via Nginx/GitHub Pages/Cloudflare Pages, and update `README.md` to mark the live API URL as archived.

---

## 2. Hosting Duration & Link-Rot Protection (Part G)

- **Expected Pilot Hosting Duration:** `3 months` (controlled usability pilot on low-cost single-node VPS at `~$4.50–$6.00/month`, funded by project developers).
- **End-of-Hosting Plan:** When the 3-month pilot ends, live compute is decommissioned, the final tagged GitHub release + `static_fallback/index.html` remain archived, and `README.md` must immediately replace any expired live URL with a pointer to the static fallback and `./scripts/demo_local.sh`.

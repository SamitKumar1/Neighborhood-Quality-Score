# Phase 3, Task 3.2 — Pre-Implementation Repository Audit

**Date:** 2026-12-08  
**Lead:** Developer 1  
**Reviewer:** Developer 2  
**Status:** Complete

---

## 1. Existing Database, Backend & Docker State

1. **Database files:**
   - `database/init.sql` exists and enables `postgis`, `postgis_topology`, and `pgcrypto` using `CREATE EXTENSION IF NOT EXISTS`.
   - `database/README.md` exists and notes that `init.sql` runs only on first volume initialization and subsequent schema changes must use versioned migrations.
   - `database/schema.sql`, `database/erd.md`, and `database/schema_documentation.md` do **not** exist yet.
2. **PostgreSQL & PostGIS version:**
   - `docker-compose.yml` pins `postgis/postgis:16-3.4-alpine` (PostgreSQL 16 + PostGIS 3.4).
   - At audit start, the Docker daemon was stopped and no PostgreSQL service was listening on `localhost:5432`.
   - Root `.env` does not exist; `backend/.env` exists locally (gitignored) and `docker-compose.yml` requires `POSTGRES_USER` and `POSTGRES_PASSWORD` from `--env-file` or root `.env`.
3. **Alembic status:**
   - `alembic` (`1.20.1`) is listed in `backend/requirements.txt` and installed in `backend/venv`, but `backend/alembic.ini` and `backend/alembic/` do **not** exist.
4. **Application tables:**
   - **0** application tables exist. `backend/app/models/__init__.py`, `schemas/__init__.py`, and `services/__init__.py` are empty skeletons.
5. **Configuration & dependency conflicts identified:**
   - **Conflict 1 (DB URL):** `backend/app/core/config.py` defines `Settings.database_url` with fallback `postgresql://nqs_user:change-me@localhost:5432/neighborhood_quality`, whereas `backend/app/database/connection.py` bypasses `Settings` and builds a `postgresql+psycopg` URL with fallback `nqs_local` / `neighbourhood_score`. Resolution: unify via `Settings` in `config.py` (ADR-004).
   - **Conflict 2 (Missing spatial packages):** `geoalchemy2`, `shapely`, and `pydantic-settings` are not in `backend/requirements.txt` or `backend/venv`.
   - **Conflict 3 (Pytest discovery):** Running `pytest` from `backend/` without `tests/` collects `backend/research/aqi/archive/test_aqi_formats.py` and fails on a missing `response_format` fixture. Resolution: add `backend/pyproject.toml` with `testpaths = ["tests"]` and `pythonpath = ["."]` (ADR-007).
6. **Task 3.1 Decisions & ADR Status:**
   - **Accepted (Phase 1/2 in `docs/decisions.md`):** Canonical 5-locality registry (`validated_localities.json`), Mohan Nagar `Low` confidence proxy, V1 indicator shortlist, missingness/zero-imputation prohibition, current vs. future vs. real-estate separation, and `99acres` publication restriction.
   - **Proposed (Task 3.1 `docs/adr/ADR-001..007.md`):** Remain `Proposed` until Developer 1 & Developer 2 sign-off; Task 3.2 implements the schema/migration structure consistent with these recommendations without silently altering their ADR status.

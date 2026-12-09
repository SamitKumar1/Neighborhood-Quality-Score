# ADR-001: Database Migration Tool

- **Status:** Proposed
- **Date:** 2026-12-08
- **Related Files:** `backend/requirements.txt`, `database/README.md`, `docs/architecture.md`, `docs/decisions.md`

## Context
`alembic` (`1.20.1`) is already listed in `backend/requirements.txt` and installed in `backend/venv`, and `database/README.md` instructs keeping schema changes in versioned migrations. However, no `alembic/` directory or `alembic.ini` has been initialized yet.

## Options Considered
1. **Alembic** (with SQLAlchemy 2.x + GeoAlchemy2 metadata autogenerate).
2. **Raw SQL migration scripts** (custom runner or Flyway/Sqitch).

## Decision
Use **Alembic** initialized under `backend/alembic/` and `backend/alembic.ini`, wired to `Settings.database_url` and `Base.metadata`.

## Consequences
- Compatible with existing `requirements.txt`, `SQLAlchemy 2.1.9`, and `psycopg 3.3.9`.
- Requires configuring `alembic/env.py` to ignore PostGIS system/topology tables (`spatial_ref_sys`, `topology.*`) during `--autogenerate`.
- `database/init.sql` remains solely for container first-boot extension creation (`postgis`, `postgis_topology`, `pgcrypto`).

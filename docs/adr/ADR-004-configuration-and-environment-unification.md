# ADR-004: Configuration and Environment Unification

- **Status:** Proposed
- **Date:** 2026-12-08
- **Related Files:** `backend/app/core/config.py`, `backend/app/database/connection.py`, `.env.example`

## Context
Currently `backend/app/core/config.py` defines `Settings` with fallback `postgresql://nqs_user:change-me@localhost:5432/neighborhood_quality`, while `backend/app/database/connection.py` bypasses `Settings` and reads `os.getenv("DATABASE_URL")` with fallback `postgresql+psycopg://nqs_local@localhost:5432/neighbourhood_score`.

## Options Considered
1. **Unify on `pydantic-settings` `BaseSettings`** in `backend/app/core/config.py` and have `connection.py` and `alembic/env.py` import `get_settings().database_url`.
2. **Keep `os.getenv` duplicated** across `config.py`, `connection.py`, and scripts.

## Decision
Unify all configuration in `backend/app/core/config.py` using **`pydantic-settings`** (with `postgresql+psycopg` driver normalization) and remove duplicate env-reading logic from `connection.py`.

## Consequences
- Eliminates conflicting database URL defaults between `config.py` and `connection.py`.
- Requires adding `pydantic-settings` to `backend/requirements.txt` in Task 3.2.

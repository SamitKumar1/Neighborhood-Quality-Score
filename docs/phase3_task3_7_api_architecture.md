# Phase 3, Task 3.7 — FastAPI Data Access Architecture

**Date:** 2026-12-09  
**Lead:** Developer 1

## 1. Layered Request Flow

`HTTP Request → FastAPI v1 Router (backend/app/api/v1/) → Service + PublicationPolicy (backend/app/services/) → Repository (backend/app/repositories/) → SQLAlchemy/PostGIS → PostgreSQL 16`

- **Routers (`api/v1/`):** `localities.py`, `indicators.py`, `sources.py`, `router.py`, plus `api/health.py` under `/api/v1/health`.
- **Services (`services/`):** `locality_service.py`, `indicator_service.py`, `source_service.py`, `publication_policy.py`.
- **Repositories (`repositories/`):** `locality_repository.py`, `indicator_repository.py`, `source_repository.py`.
- **Schemas (`schemas/`):** `common.py`, `locality.py`, `indicators.py`, `source.py` (Pydantic v2).
- **Error Handling (`core/errors.py`):** Sanitized `400`, `404`, `422`, `500` JSON responses without leaking stack traces or SQL.

## 2. Running Locally

```bash
# 1. Start PostgreSQL + PostGIS
docker compose --env-file backend/.env up -d db --wait

# 2. Apply migrations (if needed)
cd backend && ./venv/bin/alembic upgrade head

# 3. Run full test suite (37 tests)
cd backend && ./venv/bin/pytest -v

# 4. Start FastAPI server
cd backend && ./venv/bin/uvicorn app.main:app --reload --port 8000
```
- Swagger UI: `http://127.0.0.1:8000/docs`
- OpenAPI JSON: `http://127.0.0.1:8000/openapi.json`

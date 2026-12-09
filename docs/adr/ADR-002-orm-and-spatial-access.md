# ADR-002: ORM and Spatial Access Layer

- **Status:** Proposed
- **Date:** 2026-12-08
- **Related Files:** `backend/app/database/connection.py`, `backend/requirements.txt`

## Context
`backend/app/database/connection.py` already defines SQLAlchemy 2.x `DeclarativeBase`, `SessionLocal`, and `psycopg` v3 (`postgresql+psycopg`). Phase 3 requires PostGIS spatial columns (`Point`, `LineString`, `Polygon`) and geodesic queries (`ST_Distance`, `ST_DWithin`).

## Options Considered
1. **SQLAlchemy 2.x ORM + GeoAlchemy2 + Shapely** (for spatial types and WKB/GeoJSON conversion).
2. **Direct raw SQL via `psycopg`** without ORM models.

## Decision
Use **SQLAlchemy 2.x ORM + GeoAlchemy2 + Shapely** on top of the existing `psycopg` v3 driver, while allowing `text()` or SQLAlchemy `func.ST_*` expressions for spatial aggregations.

## Consequences
- Preserves existing `Base` and `get_db()` dependency injection pattern.
- Requires adding `geoalchemy2` and `shapely` to `backend/requirements.txt` in Task 3.2.
- Enables type-safe ORM models and Alembic migration generation.

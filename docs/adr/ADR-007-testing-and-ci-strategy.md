# ADR-007: Testing and Pytest Discovery Strategy

- **Status:** Proposed
- **Date:** 2026-12-08
- **Related Files:** `backend/tests/test_health.py`, `backend/research/aqi/archive/test_aqi_formats.py`, `docker-compose.yml`

## Context
Running `pytest` from `backend/` currently fails unless `PYTHONPATH=.` is set and `tests/` is passed explicitly, because `pytest` otherwise collects `backend/research/aqi/archive/test_aqi_formats.py` and errors on a missing `response_format` fixture.

## Options Considered
1. **Add `backend/pyproject.toml`** configuring `[tool.pytest.ini_options]` with `pythonpath = ["."]` and `testpaths = ["tests"]`, and run DB/spatial integration tests against the Docker PostGIS container.
2. **Delete or rename `research/aqi/archive/` files**.

## Decision
Add **`backend/pyproject.toml`** with `pythonpath = ["."]` and `testpaths = ["tests"]` (preserving `backend/research/` untouched), and structure Phase 3 tests into unit, DB/spatial integration, ingestion parity, and FastAPI `TestClient` suites.

## Consequences
- `pytest` runs cleanly from `backend/` with zero arguments.
- Phase 2 archive files remain untouched.
- Enables clean CI/local verification in Task 3.8.

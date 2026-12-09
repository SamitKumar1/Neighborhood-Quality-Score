# Phase 3, Task 3.8 — Integration Test Strategy

1. **Workstream A (Database & Migrations):** Verify clean initialization in disposable DB `nqs_test_disposable`, `alembic check`, `EXPLAIN` spatial index usage (`ST_DWithin`), constraints, and transaction rollback.
2. **Workstream B (Ingestion):** Verify 10-domain reconciliation, idempotent re-run (`0` duplicates), `NULL` preservation, coordinates, units, and provenance.
3. **Workstream C (Geospatial):** Verify `EPSG:4326`, independent geodesic distance parity (`0.0000 km` diff on AQI/Transit), Mohan Nagar `low` confidence, and Pratap Vihar `>5 km` disclosure.
4. **Workstream D & E (FastAPI & E2E):** Verify all 13 `/api/v1/` endpoints across all 5 canonical localities, date filtering, empty-range handling, `404`/`400` errors, frontend-ready schemas, and all 9 `99acres` publication-gate paths.
5. **Workstream F (Failure & Regression):** Verify malformed GeoJSON, missing files, invalid coordinates, rollback with zero orphans, and full regression (`pytest -v`).

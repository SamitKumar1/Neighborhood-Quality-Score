# Phase 3, Task 3.4 — Ingestion Architecture

**Date:** 2026-12-09  
**Lead:** Developer 1  
**Reviewer:** Developer 2

## 1. Pipeline Lifecycle (`BasePipeline`)

Every domain pipeline inherits from `backend/app/ingestion/core/base.py` (`BasePipeline`) and executes:

1. **Checksum & Registry Sync:** Computes SHA-256 of the input path and idempotently syncs `data_sources` and `source_datasets` from `data_contracts/source_registry.csv`.
2. **Run Start:** Creates a `data_ingestion_runs` row (`status='running'`, `pipeline_version='1.0.0'`, `file_checksum`).
3. **Read & Normalize:** Reads CSV/JSON/GeoJSON read-only, converts blank/`NA`/`NaN` tokens to `NULL` (`clean_null`), parses IST timestamps/dates, and builds `EPSG:4326` WKT geometries.
4. **Validate & Deduplicate:** Applies Task 3.3 validation rules (`PASS`, `PASS_WITH_WARNINGS`, `QUARANTINED`, `REJECTED`) and collapses exact intra-batch duplicates on `conflict_columns()`.
5. **Staging & Transactional Load:** Writes valid staged batches inside an atomic SQLAlchemy transaction using PostgreSQL `INSERT ... ON CONFLICT DO NOTHING / DO UPDATE ... RETURNING id`.
6. **Reconciliation & Quality Checks:** Updates `data_ingestion_runs`, inserts `data_quality_checks` rows, and writes a JSON report to `backend/logs/ingestion/`.
7. **Failure Recovery:** Any exception rolls back the production transaction and records `status='failed'` + `error_summary` in `data_ingestion_runs`.

## 2. Schema Adjustment Discovered During Ingestion

- **Finding:** `healthcare_facilities.csv` contains OSM `speciality` strings up to `138` characters, exceeding Task 3.2's `VARCHAR(120)` limit (`StringDataRightTruncation`).
- **Resolution:** Added Alembic migration `77a8a052f970_widen_healthcare_speciality_to_text.py` widening `healthcare_facilities.speciality` to `TEXT` and updated `database/schema.sql`.

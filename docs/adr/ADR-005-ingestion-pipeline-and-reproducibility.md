# ADR-005: Ingestion Pipeline Organization and Provenance Contracts

- **Status:** Proposed
- **Date:** 2026-12-08
- **Related Files:** `backend/research/`, `docs/phase3_architecture.md`

## Context
Phase 2 produced 20+ standalone research scripts under `backend/research/*/scripts/`. Phase 3 needs reproducible, idempotent database ingestion with `ingestion_runs` and `data_quality_checks` tracking without breaking or duplicating Phase 2 research artifacts.

## Options Considered
1. **Create `backend/app/pipelines/`** with a shared `IngestionRunner` contract, Pydantic row validators, and domain loaders that consume authoritative Phase 2 processed CSVs/GeoJSONs.
2. **Modify `backend/research/` scripts in-place** to write directly to PostgreSQL.

## Decision
Create **`backend/app/pipelines/`** for Phase 3 ingestion, leaving `backend/research/` scripts and processed files untouched as Phase 2 evidence.

## Consequences
- Preserves Phase 2 reproducibility and raw/processed immutability.
- Ensures every DB load records `ingestion_runs`, file checksums, and `data_quality_checks`.
- Allows fixing minor Phase 2 bugs (e.g., `NaN` truthiness in `process_facilities.py`) cleanly in Phase 3 loaders.

# ADR-006: API Versioning, Disclosure Envelope, and 99acres Publication Gate

- **Status:** Proposed
- **Date:** 2026-12-08
- **Related Files:** `backend/app/main.py`, `docs/decisions.md`, `docs/data-quality-and-source-evaluation.md`

## Context
`backend/app/main.py` already mounts routers under `/api/v1`. `docs/decisions.md` mandates explicit disclosures (Mohan Nagar `Low` confidence, geodesic proximity caveat, ODbL/CC-BY-4.0 attribution) and `99acres` licensing remains `Not verified`.

## Options Considered
1. **Keep `/api/v1`**, standardize Pydantic v2 response envelopes (`data`, `coverage`, `confidence`, `disclosures`), and hard-gate `99acres` data from public endpoints via `source_datasets.publication_gate`.
2. **Expose raw 99acres asking prices** on public endpoints with a disclaimer.

## Decision
Retain **`/api/v1`**, enforce a **disclosure-complete Pydantic v2 response envelope**, and **block public API exposure of `99acres` data** until licensing is formally cleared before Task 3.7.

## Consequences
- Prevents unauthorized commercial/public redistribution of `99acres` data.
- Guarantees every frontend view receives provenance, coverage, and confidence metadata from the API.

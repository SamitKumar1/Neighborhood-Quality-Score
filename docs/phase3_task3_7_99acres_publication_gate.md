# Phase 3, Task 3.7 — 99acres Mandatory Licensing & Publication Gate

**Gate Outcome:** **`INTERNAL_ONLY`** *(Public API exposure blocked; `publication_eligibility = 'gated_pending_licensing'`)*  
**Date:** 2026-12-09  
**Decision Reference:** [`docs/decisions.md`](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/docs/decisions.md) (*99acres Data Redistribution and Public API Restriction*)

---

## 1. Evidence & Registry Classification

- `data_contracts/source_registry.csv` classifies `99acres_asking_prices_v1` as `licensing_classification = not_verified`, `scoring_eligibility = ineligible`, `ml_eligibility = conditional`, and `publication_eligibility = gated_pending_licensing`.
- Task 3.2 enforced this at the PostgreSQL layer via the `public_property_price_observations` view (`WHERE ppo.publication_eligibility = 'public' AND sd.publication_eligibility IN ('public', 'public_with_attribution')`), which returns `0` rows for `99acres`.

## 2. Affected Routes & Enforcement

1. `GET /api/v1/localities/{id}/property-prices` — Queries `public_property_price_observations` through `PublicationPolicy`. Returns explicit `locality_prices_status = "SOURCE_NOT_CLEARED"` (`99acres` excluded), while optionally returning `NHB RESIDEX` (`Ghaziabad`) and `RBI HPI` (`Delhi`) strictly under a separate `market_benchmarks` section with explicit city-level geographic labels.
2. `GET /api/v1/localities/{id}/overview` & `GET /api/v1/localities/compare` — Use the exact same `PropertyPriceService` and `PublicationPolicy`; never leak `99acres` rows or derived metrics.
3. `GET /api/v1/sources` — Exposes dataset metadata from `source_datasets` (`publication_eligibility`, `known_limitations`) without exposing underlying `99acres` observations or internal file paths.

## 3. Future Internal Research Access

Authenticated internal-only research endpoints are outside V1 public API scope and documented as future work.

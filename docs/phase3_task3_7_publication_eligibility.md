# Phase 3, Task 3.7 — Publication Eligibility Enforcement

1. **Centralized Policy (`backend/app/services/publication_policy.py`):** Only datasets with `source_datasets.publication_eligibility IN ('public', 'public_with_attribution')` are eligible for public observation queries.
2. **Database View Enforcement:** `IndicatorRepository.get_public_locality_prices()` queries `public_property_price_observations` (PostgreSQL view filtering `publication_eligibility = 'public'`), returning `0` rows for `99acres_asking_prices_v1` (`gated_pending_licensing`).
3. **Cross-Endpoint Consistency:** `/property-prices`, `/overview`, and `/compare` all invoke `IndicatorService.get_property_prices()`, guaranteeing identical `SOURCE_NOT_CLEARED` enforcement across every public route.
4. **Geographic Benchmark Separation:** `NHB RESIDEX` (`Ghaziabad`) and `RBI HPI` (`Delhi`) retain explicit `geographic_area` and `geographic_resolution = 'city'` labels and are never presented as locality-level prices.

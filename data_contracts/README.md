# Data Contracts & Source Registry (`data_contracts/`)

This directory defines the canonical intermediate data-contract layer between Phase 2 processed datasets and the Task 3.2 PostgreSQL/PostGIS database schema:

```
Original Source → Raw File → Source-Specific Mapping → Canonical Data Contract → Validation → PostgreSQL/PostGIS
```

## Directory Layout

- `source_registry.csv` — Machine-readable inventory of all discovered Phase 2 processed datasets, licensing, and 3-gate eligibility (`scoring_eligibility`, `ml_eligibility`, `publication_eligibility`).
- `source_registry.md` — Source classification vocabulary, versioning rules, and eligibility definitions.
- `validation_rules.md` — Standardized validation rules, severity levels, and `PASS` / `PASS_WITH_WARNINGS` / `QUARANTINED` / `REJECTED` policy.
- `common/provenance.json` — Shared provenance and missingness metadata contract.
- `<domain>/canonical.json` — Canonical target schema for each domain (`aqi`, `education`, `healthcare`, `green_cover`, `transit`, `crime`, `property_prices`, `market_hpi`, `infrastructure_projects`, `accessibility`, `localities`).
- `<domain>/*_mapping.json` — Source-specific field-to-canonical mappings for each actual processed dataset.

## Design Rules

1. **Format:** Standard JSON (`.json`) is used so contracts parse natively with Python's `json` module and Pydantic v2 without adding external YAML dependencies.
2. **Zero-imputation:** Missing values remain `null`; never coerce missing data to `0`.
3. **Strict separations:** `99acres` remains `gated_pending_licensing`; `crime` remains macro context only; `infrastructure_projects` (`INFRA-08`/`09` proposed) remain separate from operational `transit_infrastructure`.

# Source Registry Documentation

**Registry File:** `data_contracts/source_registry.csv`  
**Database Mirror:** `data_sources` and `source_datasets` (Task 3.2 PostgreSQL schema)

## 1. Source Classification Vocabulary

| `source_category` | Definition | Examples |
|---|---|---|
| `government_monitoring` | Continuous or periodic government environmental/telemetry feeds | CPCB CCR 24H/1H, data.gov.in AQI API |
| `official_government` | Statutory statistical reports, agency registers, or valuation schedules | NCRB, UP SCRB, NCRTC, DMRC, GDA, NHAI, IGRS UP |
| `open_data` | Community-maintained open geospatial databases | OpenStreetMap (Overpass API / Nominatim) |
| `satellite` | Earth-observation satellite imagery and derived LULC products | Copernicus Sentinel-2 L2A, ESA WorldCover |
| `manual_portal_extraction` | Manually compiled observations from commercial real-estate portals | 99acres asking-price series |
| `government_hpi` | Official central/housing bank price index series | NHB RESIDEX, RBI HPI |

## 2. Dataset Identity & Versioning Rules

- A **source organization** (`data_sources.source_code`, e.g., `cpcb`) is distinct from a **source dataset** (`source_datasets.dataset_code`, e.g., `cpcb_historical_24h_v1`).
- Multiple versions or temporal frequencies of the same provider (e.g., `cpcb_historical_24h_v1`, `cpcb_historical_1h_v1`, `datagovin_realtime_aqi_v1`) are registered as distinct `source_dataset_id` rows.
- `source_registry.csv` serves as the version-controlled seed/review artifact; Task 3.4 ingestion pipelines synchronize it idempotently into `data_sources` and `source_datasets`.

## 3. Three-Gate Eligibility Definitions

1. **`scoring_eligibility`:** `eligible` | `conditional` | `context_only` | `ineligible`
   - `context_only`: District/city macro context only (e.g., Crime, NHB RESIDEX, RBI HPI) — never locality-scored.
2. **`ml_eligibility`:** `yes` | `conditional` | `no`
   - Preserves Phase 2 temporal-alignment verdicts (e.g., `99acres` = `conditional` / `EXPERIMENTAL_PIPELINE_ONLY`).
3. **`publication_eligibility`:** `public` | `public_with_attribution` | `gated_pending_licensing` | `internal_only`
   - `99acres` is locked to `gated_pending_licensing` and blocked from public API views (`public_property_price_observations`).

## 4. Unknown / Unavailable Metadata

Unavailable `publication_date` or `license_status` values are recorded explicitly as `unknown` or `not_verified` (or `NULL` in SQL) — never fabricated.

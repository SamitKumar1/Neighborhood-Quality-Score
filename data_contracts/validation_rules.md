# Data Validation Specifications & Quarantine Policy

## 1. Ingestion Validation Outcomes

| Outcome | Meaning | Pipeline Action |
|---|---|---|
| `PASS` | All structural, type, domain, spatial, and provenance rules satisfied | Insert/upsert into target PostgreSQL table |
| `PASS_WITH_WARNINGS` | Optional metadata missing (`NULL` ownership, missing facility name, partial quarter flag) | Insert with `NULL` preserved; log warning in `data_quality_checks` |
| `QUARANTINED` | Unresolved FK (`station_id`, `locality_id`), unsupported unit, or invalid geometry | Hold out of production table; log failure details and record ID |
| `REJECTED` | Missing required primary/natural key, invalid lat/lon (`[-90,90]`/`[-180,180]`), negative count/price, or `proposed` infra in operational transit | Reject record; increment `records_rejected` on `data_ingestion_runs` |

## 2. Core Validation Rules

| Rule ID | Domain | Field / Relationship | Condition | Severity | Outcome on Fail |
|---|---|---|---|---|---|
| `GEN-01` | All | `source_dataset_id` | Must resolve to `source_datasets.id` | Error | `REJECTED` |
| `GEN-02` | All | Missing values | Blank/`NA`/`NaN` must map to `NULL`, never `0` | Error | `REJECTED` |
| `GEO-01` | Spatial | `latitude`, `longitude` | `-90 <= lat <= 90`, `-180 <= lon <= 180` | Error | `REJECTED` |
| `GEO-02` | Spatial | `geom` | Valid `EPSG:4326` geometry matching expected type | Error | `QUARANTINED` |
| `AQI-01` | AQI | `pollutant_code` | Must be in `{PM2.5, PM10, NO2, SO2, NH3, CO, O3, PB}` | Error | `QUARANTINED` |
| `AQI-02` | AQI | `CO`, `O3` (`24H`) | Must never be used for 8H CPCB sub-index calculation | Error | `REJECTED` |
| `AQI-03` | AQI | `value` | `NULL` or `>= 0` | Error | `REJECTED` |
| `FAC-01` | Healthcare | `facility_category` | Must map to 8 distinct categories (never merge into `hospital`) | Error | `REJECTED` |
| `FAC-02` | Edu/Health | `ownership`, `capacity` | Unverified attributes remain `NULL` | Warning | `PASS_WITH_WARNINGS` |
| `GRN-01` | Green Cover | `mean_ndvi`, `median_ndvi` | `-1.0 <= ndvi <= 1.0`, `buffer_km > 0` | Error | `REJECTED` |
| `TRN-01` | Transit | `operational_status` | Must be `operational` or `completed` (never `proposed`) | Error | `REJECTED` |
| `INF-01` | Infra Projects | `expected_operational_date` vs `actual_operational_date` | Never copy expected date into actual date | Error | `REJECTED` |
| `CRM-01` | Crime | `geographic_resolution` | Must be `district`, `metro_city`, or `state`; `cases_count >= 0` or `NULL` | Error | `REJECTED` |
| `PRC-01` | Property Prices | `price_per_sqft`, `price_type` | `> 0` or `NULL`; `asking_price` distinct from `registered_transaction` | Error | `REJECTED` |
| `PRC-02` | Property Prices | `is_partial_period` | `2026-Q4` (`Till Nov 2026`) must be `true` | Error | `REJECTED` |
| `PRC-03` | Property Prices | `publication_eligibility` | `99acres` must be `gated_pending_licensing` | Error | `REJECTED` |
| `HPI-01` | Market HPI | `geographic_area`, `index_name` | RBI `Delhi` never mapped to `Ghaziabad`; NHB Assessment vs Market distinct | Error | `REJECTED` |

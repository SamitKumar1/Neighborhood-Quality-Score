# Phase 3, Task 3.3 — Contract-to-Database Schema Mapping

**Reviewer:** Developer 1  
**Database Reference:** `database/schema.sql`, `backend/app/models/*.py` (Task 3.2)  
**Status:** Verified — 100% alignment with zero schema changes required

---

## 1. Canonical Contract → PostgreSQL Table Mapping

| Contract ID | Canonical Entity | Database Table | Key Database Columns & Types | Mapping Status |
|---|---|---|---|---|
| `localities_canonical_v1` | Locality Registry | `localities` | `locality_code`, `name`, `latitude`, `longitude`, `reference_point_geom` (`Point,4326`), `boundary_geom` (`MultiPolygon,4326`), `reference_point_type`, `coordinate_confidence`, `coordinate_source`, `boundary_availability_status`, `limitations` | **Exact Match** |
| `aqi_stations_canonical_v1` | AQI Stations | `aqi_stations` | `station_code`, `official_name`, `latitude`, `longitude`, `geom` (`Point,4326`), `source_dataset_id` | **Exact Match** |
| `aqi_canonical_v1` | AQI Observations | `aqi_observations` | `station_id`, `pollutant_code`, `value` (`Numeric(12,4)`, nullable), `unit`, `averaging_period`, `observed_date`, `observed_at`, `source_dataset_id`, `ingestion_run_id`, `original_record_id`, `collected_at` | **Exact Match** |
| `education_canonical_v1` | Education Facilities | `education_facilities` | `facility_code`, `name`, `facility_type`, `education_level`, `ownership`, `latitude`, `longitude`, `geom` (`Point,4326`), `source_dataset_id`, `original_record_id` | **Exact Match** |
| `healthcare_canonical_v1` | Healthcare Facilities | `healthcare_facilities` | `facility_code`, `name`, `facility_category` (8-value `CHECK`), `facility_subtype`, `ownership`, `capacity`, `latitude`, `longitude`, `geom` (`Point,4326`), `source_dataset_id`, `original_record_id` | **Exact Match** |
| `green_cover_canonical_v1` | Green Cover NDVI | `green_cover_observations` | `locality_id`, `observation_period`, `season_tag`, `acquisition_date`, `buffer_km`, `mean_ndvi`, `veg_pct_gt_0_20`, `satellite_product`, `scene_id`, `resolution_m`, `source_dataset_id` | **Exact Match** |
| `green_spaces_canonical_v1` | OSM Green Spaces | `green_spaces` | `space_code`, `name`, `green_space_category`, `geom` (`Geometry,4326`), `source_dataset_id`, `original_record_id` | **Exact Match** |
| `transit_canonical_v1` | Operational Transit | `transit_infrastructure` | `infra_code`, `name`, `infra_type`, `operational_status` (`operational`/`completed` `CHECK`), `geom` (`Geometry,4326`), `source_dataset_id`, `original_record_id` | **Exact Match** |
| `accessibility_canonical_v1` | Locality Accessibility | `locality_accessibility` | `locality_id`, `target_entity_type`, `aqi_station_id` (+ typed FKs), `distance_km`, `distance_unit`, `distance_method`, `source_dataset_id` | **Exact Match** |
| `crime_canonical_v1` | Crime Context | `crime_observations` | `administrative_unit`, `geographic_resolution`, `crime_category`, `cases_count`, `reporting_year`, `reporting_authority`, `source_dataset_id`, `original_record_id` | **Exact Match** |
| `property_prices_canonical_v1` | Property Prices | `property_price_observations` (+ `public_property_price_observations` view) | `locality_id`, `observation_quarter`, `observation_period`, `is_partial_period`, `price_per_sqft`, `property_category`, `area_basis`, `price_type`, `publication_eligibility`, `source_dataset_id`, `original_record_id` | **Exact Match** |
| `market_hpi_canonical_v1` | Market Benchmarks | `market_benchmarks` | `provider`, `index_name`, `geographic_area`, `geographic_resolution`, `index_type`, `base_year`, `observation_quarter`, `index_value`, `source_dataset_id`, `original_record_id` | **Exact Match** |
| `infrastructure_projects_canonical_v1` | Infra Projects | `infrastructure_projects` | `project_code`, `name`, `infrastructure_type`, `status`, `announcement_date`, `construction_start_date`, `expected_operational_date`, `actual_operational_date`, `source_dataset_id` | **Exact Match** |
| `project_locality_impact_canonical_v1` | Project-Locality Impact | `project_locality_impact` | `project_id`, `locality_id`, `distance_km`, `distance_method`, `impact_type`, `impact_confidence`, `source_dataset_id` | **Exact Match** |

---

## 2. Verification Notes

- **No schema changes required:** Every canonical field maps cleanly to an existing Task 3.2 column with matching nullability, types, SRID `4326`, and uniqueness constraints.
- **Deferred dataset:** `up_circle_rates_ghaziabad_v1` (`0` rows) has a registry entry in `source_registry.csv` (`Deferred`) and no active ingestion mapping for V1.

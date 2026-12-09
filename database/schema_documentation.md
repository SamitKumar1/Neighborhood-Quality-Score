# Database Schema Documentation (Task 3.2)

**Database Engine:** PostgreSQL 16 + PostGIS 3.4 (`EPSG:4326`)  
**Migration Chain:** `c027bfa21d6e` (initial_schema) → `b4ff263e0a3e` (seed 5 canonical localities + `public_property_price_observations` view) → `77a8a052f970` (widen `healthcare_facilities.speciality` to `TEXT`)  
**Canonical SQL:** `database/schema.sql`  
**ORM Models:** `backend/app/models/` (`core.py`, `indicators.py`, `infrastructure.py`, `scoring.py`)

---

## 1. Core Provenance & Locality Tables

| Table | Purpose | Primary Key | Key Constraints & Indexes |
|---|---|---|---|
| `localities` | Canonical V1 5-locality registry & future expansion | `id` (UUID) | Unique `locality_code`, `name`; `CHECK` lat/lon bounds, `reference_point_type`, `coordinate_confidence` (`Mohan Nagar` = `low`), `boundary_availability_status`; GiST on `reference_point_geom` (`Point,4326`) & nullable `boundary_geom` (`MultiPolygon,4326`) |
| `data_sources` | Original data provider & license registry | `id` (UUID) | Unique `source_code` (B-tree) |
| `source_datasets` | Dataset versions & separated eligibility gates | `id` (UUID) | Unique `dataset_code`; FK `source_id -> data_sources.id`; `CHECK` `scoring_eligibility`, `ml_eligibility`, `publication_eligibility` (`99acres` = `gated_pending_licensing`) |
| `data_ingestion_runs` | Audit trail for ETL executions | `id` (UUID) | FK `dataset_id -> source_datasets.id`; `CHECK` `status` & non-negative record counts |
| `data_quality_checks` | Automated validation checks per run/dataset | `id` (UUID) | FKs `dataset_id`, `ingestion_run_id`; `CHECK` `status` (`passed`, `warning`, `failed`) |

---

## 2. Indicator & Accessibility Tables

| Table | Purpose | Natural / Uniqueness Key | Spatial & Temporal Design |
|---|---|---|---|
| `aqi_stations` | CPCB/UPPCB monitoring stations | `station_code` | `geom` (`Point,4326`, GiST); lat/lon checks |
| `aqi_observations` | Daily/hourly pollutant readings | `(station_id, pollutant_code, observed_date, averaging_period, source_dataset_id)` | `value` nullable (`NULL` preserved, `>= 0`); supports historical coexistence across datasets; `CO`/`O3` 24H excluded from V1 AQI calculation |
| `education_facilities` | Geocoded OSM schools/colleges | `(source_dataset_id, original_record_id)` & `facility_code` | `geom` (`Point,4326`, GiST); sparse attributes (`ownership`, `education_level`) remain `NULL` |
| `healthcare_facilities` | Geocoded OSM healthcare POIs | `(source_dataset_id, original_record_id)` & `facility_code` | `geom` (`Point,4326`, GiST); `facility_category` `CHECK` keeps `hospital`, `clinic`, `pharmacy`, `doctors`, `centre`, `dentist`, `diagnostic_laboratory`, `other` separate |
| `green_cover_observations` | Sentinel-2 NDVI & WorldCover metrics | `(locality_id, season_tag, scene_id, source_dataset_id)` | Stores `raster_reference` (not raw raster blobs) + nullable `analysis_buffer_geom` (`Polygon,4326`, GiST); `acquisition_date` & `season_tag` |
| `green_spaces` | OSM parks & public green spaces | `(source_dataset_id, original_record_id)` & `space_code` | `geom` (`Geometry,4326`, GiST); kept separate from satellite NDVI |
| `transit_infrastructure` | **Operational** Metro/RRTS/roads only | `(source_dataset_id, original_record_id)` & `infra_code` | `geom` (`Geometry,4326`, GiST); `CHECK` `operational_status IN ('operational', 'completed')` blocks proposed projects |
| `locality_accessibility` | Normalized locality-to-asset distances | `id` (UUID) | Typed nullable FKs (`aqi_station_id`, `education_facility_id`, `healthcare_facility_id`, `green_space_id`, `transit_infrastructure_id`) with single-target `CHECK` constraint; `distance_km >= 0` (`wgs84_geodesic`) |
| `crime_observations` | District & Metro City macro context | `(administrative_unit, geographic_resolution, crime_category, reporting_year, reporting_authority, source_dataset_id)` | `CHECK` `geographic_resolution IN ('district', 'metro_city', 'state')`; never assigned to localities |
| `property_price_observations` | Locality quarterly prices (**99acres gated**) | `(locality_id, observation_quarter, property_category, area_basis, price_type, source_dataset_id)` | Distinguishes `asking_price` vs `registered_transaction`, `is_partial_period`, and `publication_eligibility` (`gated_pending_licensing`) |
| `market_benchmarks` | NHB RESIDEX (Ghaziabad) & RBI HPI (Delhi) | `(index_name, geographic_area, index_type, observation_quarter, source_dataset_id)` | Preserves `geographic_area` & `geographic_resolution` (`city`) |

---

## 3. Future Infrastructure & Scoring-Support Tables

- **`infrastructure_projects`:** Tracks `project_code` (`INFRA-01`–`09`+), `infrastructure_type`, `status` (`proposed`, `announced`, `approved`, `land_acquisition`, `under_construction`, `testing`, `operational`, `on_hold`, `cancelled`), and separate `expected_operational_date` vs. `actual_operational_date`. Proposed/under-construction projects never enter `transit_infrastructure` or Current Quality Score.
- **`project_locality_impact`:** Many-to-many junction (`UNIQUE (project_id, locality_id)`) storing `distance_km >= 0`, `distance_method`, `impact_type`, `impact_confidence`, `source_dataset_id`, and `verified_at`.
- **`score_snapshots` & `score_components`:** Versioned scoring storage enforcing strict separation via `score_domain IN ('current_quality', 'future_infrastructure', 'real_estate_outlook')` and explicit `missingness_status` (`available`, `partial`, `macro_context_only`, `unavailable`, `deferred`).

---

## 4. Cross-Cutting Architecture Rules

1. **Geospatial & Distance Strategy:** Source geometries use `EPSG:4326` with GiST indexes. Metric distances (`1/3/5 km` buffers, nearest station/transit) use PostGIS `::geography` (WGS84 ellipsoidal straight-line geodesic) and are never labeled as road travel time.
2. **Temporal & Historical Strategy:** `observed_date` / `observation_quarter` / `acquisition_date` are stored independently of `collected_at` and `created_at` (ingestion time). Unique keys include `source_dataset_id` so historical records coexist (`append-only` / `versioned`) without overwriting prior versions.
3. **Missingness Policy:** Missing values are stored as SQL `NULL`, never `0`. `Water` and `Power` are represented via `missingness_status = 'unavailable'`.
4. **Three-Gate Separation:** `scoring_eligibility`, `ml_eligibility`, and `publication_eligibility` are independent columns on `source_datasets`.

# Phase 5 — Scoring Methodology & Indicator Eligibility Specification (`V0.1` Frozen)

**Document Version:** `v0.1-frozen` (Task 5.1 Evidence Audit + Task 5.2 Methodology Design Workshop Freeze)  
**Freeze Date:** `2026-12-10`  
**Baseline `score_as_of_date`:** `2026-12-01` (covering data collected through `2026-12-06`; trailing 12-month AQI cycle `2025-12-01` to `2026-11-30`)  
**Scope:** Five V1 pilot localities in Ghaziabad, NCR (`Vasundhara`, `Vaishali`, `Indirapuram`, `Pratap Vihar`, `Mohan Nagar`).  
**Machine-Readable Specifications:** [config/indicator_eligibility_v1.json](../config/indicator_eligibility_v1.json) & [config/scoring_spec_v0_1.json](../config/scoring_spec_v0_1.json)  
**Literature & Survey Reference Material:** [docs/phase5_literature_and_survey_notes.md](phase5_literature_and_survey_notes.md)  
**Governance Status:** **`V0.1` Methodology Frozen** across eligibility, hierarchy, missingness, coverage, renormalization, normalization, weighting, presentation, and positioning — ready for Phase 5.3+ scoring implementation subject to Developer 1 & Developer 2 joint sign-off in [docs/decisions.md](decisions.md).

---

## 1. Mandatory Governing Principles

1. **Two Independent Assessments (Principle 3.1):** *Current Neighbourhood Quality* and *Future Infrastructure Potential* are strictly independent assessments. They must never be merged into a single overall score.
2. **Real-Estate Prices Excluded from Scoring (Principle 3.2):** Property asking prices (`99acres`), housing price indices (`NHB RESIDEX`, `RBI HPI`), appreciation, and circle rates must never enter either scoring system as inputs. Property price levels may be used only in a clearly separated post-hoc external validity check, subject to licensing and publication restrictions.
3. **No Zero-Imputation & Eight-State Missingness Taxonomy (Principle 3.3):** Missing, uncollected, suppressed, or unverified observations must never become `0`. Every indicator and score component must distinguish:
   - `NO_OBSERVATIONS` — Source active/queried, zero valid measurements in window.
   - `SOURCE_UNAVAILABLE` — No public or authorized telemetry/dataset exists (e.g., Water, Power).
   - `INSUFFICIENT_COVERAGE` — Spatial proximity or temporal completeness fails minimum eligibility threshold (e.g., `< 75%` seasonal AQI days, or monitor gap exceeding threshold).
   - `UNCERTAIN_GEOGRAPHIC_REFERENCE` — Locality point proxy is low-confidence or unverified (`Mohan Nagar` `node:6397652318`; missing ward boundaries).
   - `NOT_YET_COLLECTED` — Upstream dataset identified/scheduled but not yet ingested (`UP Circle Rates` OCR).
   - `NOT_APPLICABLE` — Indicator or sub-category does not apply structurally (e.g., `INFRA-08`/`09` in Current Quality).
   - `RESTRICTED_PUBLICATION` — Commercial or legal redistribution unverified (`99acres` `SOURCE_NOT_CLEARED`).
   - `INVALID_OBSERVATION` — Failed schema, unit, averaging-period, or plausibility checks (e.g., `24H` `CO`/`O3` for CPCB 8H AQI; rotated SCRB PDF tables).
4. **Score Suppression (Principle 3.4):** A numerical score must not be published if underlying evidence fails approved coverage, quality, comparability, or geographic eligibility requirements. (In V1, this applies directly to Water, Power, and the numerical Future Infrastructure Score pending DPR alignment.)
5. **Versioned Methodology (Principle 3.5):** Every published score snapshot (`score_snapshots`) must record `methodology_version`, `scoring_date` (`score_as_of_date`), and linked input evidence (`score_components.evidence_metadata`). Updates must create new versioned snapshots without overwriting historical results.
6. **Avoid False Precision (Principle 3.6):** Public-facing results must never present decimals such as `76.43` as exact physical measurements; scores must be communicated as rounded integers or tiers/bands paired with an approved sensitivity range and geographic confidence badge.
7. **Honest Scope (Principle 3.7):** Water availability and power reliability remain `Planned but unavailable` (`UNAVAILABLE`) until validated locality-level data and methodology exist. The Current Quality Score must explicitly list its covered domains (`Air Quality`, `Education Accessibility`, `Healthcare Accessibility`, `Green Environment`, `Operational Transit`) and must never be described as a complete measure of livability.

---

## 2. Part A — Audit of Existing Phase 3 & Phase 4 Evidence

All findings below were verified directly against repository artifacts, PostgreSQL 16 / PostGIS 3.4 tables, API services, and frontend dashboards:

1. **Canonical Locality Registry (`backend/research/aqi/processed/validated_localities.json` & `localities` table):**
   - `5` localities: **Vasundhara** (`28.6628814, 77.3757245`, `high`, `way:513482517`), **Vaishali** (`28.6471629, 77.3346949`, `medium`, `node:10811714127`), **Indirapuram** (`28.6380466, 77.3644168`, `medium`, `way:113685210`), **Pratap Vihar** (`28.6444638, 77.4097432`, `medium`, `node:4009531294`), **Mohan Nagar** (`28.6785372, 77.3840026`, `low`, `node:6397652318` metro-station proxy under Rajendra Nagar).
   - **Critical gap:** `boundary_geom = NULL` (`boundary_availability_status = 'unavailable'`) for all 5 localities; official GDA/GNN ward polygons are absent.
2. **Database & Migrations (`backend/alembic/`, `backend/app/models/`):**
   - 20 tables populated and reconciled: `localities` (`5`), `source_datasets` (`18`), `aqi_stations` (`9`), `aqi_observations` (`68,054`), `education_facilities` (`186`), `healthcare_facilities` (`274`), `green_cover_observations` (`15`), `green_spaces` (`565`), `transit_infrastructure` (`613`), `infrastructure_projects` (`9`), `project_locality_impact` (`45`), `locality_accessibility` (`4,619`), `crime_observations` (`1,255`), `property_price_observations` (`167`), `market_benchmarks` (`117`).
   - `score_snapshots` and `score_components` schema tables exist and are currently empty (`0` rows), ready for Phase 5.2+ once weights and formulas are approved.
   - **Audit gap identified in `green_spaces`:** `area_sqm` is `NULL` for all `565` rows in PostgreSQL (`0/565` populated), even though `green_cover_locality_summary.csv` calculated polygon area percentages in `EPSG:32643`. Additionally, `green_spaces` contains non-park land cover (`grass`: 13, `wood`: 12, `grassland`: 10, `scrub`: 3) alongside `park` (490), `garden` (19), `recreation_ground` (15), `village_green` (2), `nature_reserve` (1).
   - **Audit gap identified in `transit_infrastructure` (`backend/app/ingestion/pipelines/transit.py`):** `_ROAD_TYPE_MAP` maps OSM `highway=motorway|motorway_link` to `expressway` (`158` rows: `146` `NE3` Delhi–Meerut Expressway + `12` `Hindon Elevated Road` segments) and `highway=trunk|trunk_link` to `elevated_road` (`399` rows: `NH24`, `NH9`, `GT Road`, `SH22`, flyovers). Consequently, `IndicatorService.get_transit()` reports Hindon Elevated Road Ramp (`0.220 km` from Vasundhara) under `nearest_expressway_km`, and GT Road (`0.008 km` from Mohan Nagar) under `nearest_elevated_road_km` — reversing the Phase 2 corridor table (`locality_transit_accessibility.csv`) semantics.
3. **Data Contracts & Source Registry (`data_contracts/`):**
   - `source_registry.csv` (`18` datasets), `13` canonical JSON contracts, `13` field mappings, `validation_rules.md`. All `44` backend tests pass; `backend/tests/test_data_contracts.py` enforces strict schema keys on every `*.json` inside `data_contracts/`.
4. **Geospatial & Accessibility Processing (`backend/app/geospatial/` `PROCESSING_VERSION = 3.5.0`):**
   - `ST_Distance(::geography)` WGS84 geodesic calculations match Phase 2 `geopy` benchmarks (`0.0000 km` diff for AQI stations and operational transit; `60/60` facility bands reconciled).
   - Facility accessibility persists `education_facility` (`<= 5.0 km`), `healthcare_facility` (`<= 5.0 km`), `green_space` (`<= 3.0 km`), `transit_infrastructure` (`<= 10.0 km`, operational/completed only), and all `aqi_station` (`45` rows).
5. **API & Frontend Dashboards (`backend/app/services/`, `frontend/src/features/`):**
   - `15` FastAPI endpoints enforce `PublicationPolicy` (`99acres` withheld via `SOURCE_NOT_CLEARED` and `public_property_price_observations`), `CO`/`O3` rejection on AQI queries, category separation across healthcare/education/green cover, and explicit `UNAVAILABLE` water/power cards (`WaterAvailabilityCard.tsx`, `PowerReliabilityCard.tsx`) with zero unapproved composite scores (`MethodologySection.tsx`).
   - Minor data-note in `backend/app/schemas/common.py`: current `MissingnessStatus` enum defines 6 states (`OBSERVED`, `NULL_UNAVAILABLE`, `NOT_PUBLISHED`, `SOURCE_NOT_CLEARED`, `INSUFFICIENT_COVERAGE`, `UNAVAILABLE`); Phase 5.2+ scoring schemas will map cleanly to the full 8-state taxonomy in Section 1.

---

## 3. Part B — Complete Candidate Indicator Eligibility Inventory

Eligibility classifications follow the exact 5-tier scale:
1. **`Eligible for V1 scoring`** — Verified data, reproducible pipeline, acceptable coverage/quality across localities (subject only to system-wide Mohan Nagar coordinate disclosure).
2. **`Eligible with documented limitations`** — Valid signal and reproducible pipeline, but carries material spatial-proxy, completeness, or measurement caveats requiring explicit disclosure and sensitivity bounds.
3. **`Contextual only`** — Retained in evidence dashboards and reports for interpretation/disaggregation, **not** numerically weighted in V1 composite scoring (prevents collinearity, district-disaggregation errors, or macro-price contamination).
4. **`Not currently eligible`** — Fails methodological comparability, severe OSM under-mapping, or double-counting constraints; excluded from scoring inputs.
5. **`Planned but unavailable`** — Intended domain/indicator lacking usable locality-level data or extraction in V1; placeholder preserved, excluded from scoring denominator.

| Indicator ID | Name | Domain | Source | Raw Measurement | Unit | Geo Resolution | Observation Period | Update Frequency | Data Coverage | Missingness | Validation Status | Geographic Uncertainty | Measurement Limitations | Desirable Direction | Proposed Normalization Anchor | Proposed Temporal Aggregation | Scoring Eligibility |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `IND-AQI-01` | CPCB 5-Pollutant Daily AQI | Air Quality | CPCB CCR (`cpcb_historical_24h_v1`) | Max CPCB sub-index of `PM2.5`, `PM10`, `NO2`, `SO2`, `NH3` | AQI (`0–500` scale) | Monitoring station (`1.099–5.055 km` proxy) | `2021-01-01` – `2026-11-30` (V1 window `2025-12-01` – `2026-11-30`) | Daily (`24H`) | `9,142/9,722` (`94.03%`) overall; `364/365` Indirapuram & `363/365` Vasundhara in V1 12M window | `NULL` when `< 3` pollutants or no PM; never `0` | Conditional (`5` 24H pollutants verified) | High at `Pratap Vihar` (`5.055 km`); `Low` coord proxy at `Mohan Nagar` (`3.302 km`); shared cluster (`Vaishali`/`Indirapuram`) | Excludes `CO`/`O3` (8H) and `Pb`; `24H` CSV hides `>=16h` hourly count; station != street sensor | Lower is better | Official CPCB NAQI `0–500` breakpoint scale inverted piecewise (`0`->`100`, `500`->`0`) | 4-season equal-weight mean (`DJF`, `MAM`, `JJAS`, `ON`) over trailing 12M (`>=75%` days/season) + mandatory seasonal profile | **Eligible with documented limitations** |
| `IND-AQI-PM25` | Fine Particulate Matter (`PM2.5`) | Air Quality | CPCB CCR | 24-hour mean concentration | `µg/m³` | Monitoring station | `2021-01-01` – `2026-11-30` | Daily (`24H`) | `93.89%` overall; `364/365` Indirapuram, `363/365` Vasundhara (12M) | `NULL` preserved | Conditional | Same station-proxy caveats | Constituent of `IND-AQI-01`; `26/363` days at Vasundhara exceed `250 µg/m³` CPCB Severe bound | Lower is better | CPCB `PM2.5` 24H breakpoints (`0–250+`) | 4-season profile | **Contextual only** *(avoid double-counting with `IND-AQI-01`)* |
| `IND-AQI-PM10` | Coarse Particulate Matter (`PM10`) | Air Quality | CPCB CCR | 24-hour mean concentration | `µg/m³` | Monitoring station | `2021-01-01` – `2026-11-30` | Daily (`24H`) | `93.90%` overall | `NULL` preserved | Conditional | Same station-proxy caveats | Constituent of `IND-AQI-01` | Lower is better | CPCB `PM10` 24H breakpoints (`0–430+`) | 4-season profile | **Contextual only** *(avoid double-counting with `IND-AQI-01`)* |
| `IND-AQI-NO2` | Nitrogen Dioxide (`NO2`) | Air Quality | CPCB CCR | 24-hour mean concentration | `µg/m³` | Monitoring station | `2021-01-01` – `2026-11-30` | Daily (`24H`) | `93.92%` overall | `NULL` preserved | Conditional | Same station-proxy caveats | Constituent of `IND-AQI-01` | Lower is better | CPCB `NO2` 24H breakpoints (`0–400+`) | 4-season profile | **Contextual only** *(avoid double-counting with `IND-AQI-01`)* |
| `IND-AQI-SO2` | Sulphur Dioxide (`SO2`) | Air Quality | CPCB CCR | 24-hour mean concentration | `µg/m³` | Monitoring station | `2021-01-01` – `2026-11-30` | Daily (`24H`) | `94.37%` overall | `NULL` preserved | Conditional | Same station-proxy caveats | Constituent of `IND-AQI-01`; stays in Good/Satisfactory (`< 87 µg/m³` 12M) | Lower is better | CPCB `SO2` 24H breakpoints (`0–1600+`) | 4-season profile | **Contextual only** |
| `IND-AQI-NH3` | Ammonia (`NH3`) | Air Quality | CPCB CCR | 24-hour mean concentration | `µg/m³` | Monitoring station | `2021-01-01` – `2026-11-30` | Daily (`24H`) | `91.89%` overall (`100%` missing Wave City 2026) | `NULL` preserved | Conditional | Same station-proxy caveats | Constituent of `IND-AQI-01`; Wave City gap | Lower is better | CPCB `NH3` 24H breakpoints (`0–1800+`) | 4-season profile | **Contextual only** |
| `IND-AQI-CO` | Carbon Monoxide (`CO`, 24H mean) | Air Quality | CPCB CCR | 24-hour daily mean | `mg/m³` | Monitoring station | `2021-01-01` – `2026-11-30` | Daily (`24H`) | `90.27%` (`1H` only Vasundhara 2022) | `NULL` preserved | Rejected for 8H AQI | Station-level | CPCB requires max 8H rolling mean (`MAE = 0.902 mg/m³` bias in 24H mean) | Lower is better | Incompatible with CPCB 8H table | Excluded | **Not currently eligible** |
| `IND-AQI-O3` | Ozone (`O3`, 24H mean) | Air Quality | CPCB CCR | 24-hour daily mean | `µg/m³` | Monitoring station | `2021-01-01` – `2026-11-30` | Daily (`24H`) | `93.92%` (`1H` only Vasundhara 2022) | `NULL` preserved | Rejected for 8H AQI | Station-level | CPCB requires max 8H rolling mean (`MAE = 34.05 µg/m³` bias in 24H mean) | Lower is better | Incompatible with CPCB 8H table | Excluded | **Not currently eligible** |
| `IND-AQI-PB` | Lead (`Pb`) | Air Quality | CPCB CCR | None | `µg/m³` | Monitoring station | None | N/A | `0%` (not exported in CAAQMS CSVs) | `SOURCE_UNAVAILABLE` | Unavailable | N/A | Not measured by CAAQMS stations | Lower is better | N/A | N/A | **Planned but unavailable** |
| `IND-AQI-RT` | Live Hourly AQI Snapshot | Air Quality | `data.gov.in` (`datagovin_realtime_aqi_v1`) | Instantaneous snapshot | `µg/m³` / `mg/m³` | Monitoring station | `2026-12-01` (1 snapshot) | Hourly API | `54` unique rows (`7/63` `NA`) | `NULL` preserved | Conditional | Station-level | Single snapshot only; no historical depth | Lower is better | N/A (live context only) | Point snapshot | **Contextual only** |
| `IND-EDU-01` | School Distance-Decay Accessibility | Education | OSM Overpass (`osm_education_v1`, `facility_type='school'`) | $\sum_{d_i \le 5} \exp(-d_i / 1.5)$ | Decay index (unitless, km-based) | Point (`EPSG:4326` -> geodesic) | Snapshot `2026-12-03` | Periodic snapshot | `158` schools across 5 km buffers (`24–135` per locality) | `24.1%` unnamed (`38/158`); `82.9%` no ownership; `93.7%` no level | Conditional | Straight-line geodesic from point proxy; `Mohan Nagar` `Low` | OSM mapping completeness varies; `0` verified UDISE coordinate matches; no school quality/seats | Higher is better | Hyperbolic saturation $100 \cdot A / (A + A_{50})$ with $A_{50} = 5.0$ | Latest verified snapshot (max age 12 mo) | **Eligible with documented limitations** |
| `IND-EDU-02` | College Accessibility | Education | OSM (`facility_type='college'`) | Distance / count `<= 5 km` | km / count | Point (`EPSG:4326`) | Snapshot `2026-12-03` | Snapshot | `20` colleges (`8–15` within 5 km) | `1/20` unnamed | Conditional | Geodesic proxy | Higher-education regional amenity, not neighborhood K-12 | Contextual | N/A | Snapshot | **Contextual only** |
| `IND-EDU-03` | Kindergarten Accessibility | Education | OSM (`facility_type='kindergarten'`) | Distance / count `<= 5 km` | km / count | Point (`EPSG:4326`) | Snapshot `2026-12-03` | Snapshot | `6` total (`0` in Pratap Vihar & Mohan Nagar) | Severe OSM under-mapping | Incomplete | Geodesic proxy | Missingness indistinguishable from unmapped preschools | Higher is better | Excluded | Snapshot | **Not currently eligible** |
| `IND-EDU-04` | University Accessibility | Education | OSM (`facility_type='university'`) | Distance / count `<= 5 km` | km / count | Point (`EPSG:4326`) | Snapshot `2026-12-03` | Snapshot | `2` total (`0` in 4/5 localities) | Regional facilities only | Conditional | Geodesic proxy | Macro regional institution, not neighborhood access | Contextual | N/A | Snapshot | **Contextual only** |
| `IND-EDU-05` | School Overlapping Band Counts (`1/3/5 km`) & Nearest Distance | Education | OSM (`facility_type='school'`) | Count in `1/3/5 km`; min `d` | count / km | Point (`EPSG:4326`) | Snapshot `2026-12-03` | Snapshot | `100%` of `158` schools | None | Verified math | Geodesic proxy | Highly correlated ($r = 0.930$ for 3 vs 5 km; $r = -0.960$ for 1 km vs nearest) | N/A | Retired from scoring weights to prevent double-counting | Snapshot | **Not currently eligible** *(as separate scored inputs)* |
| `IND-EDU-06` | Official District School Register (Samagra Shiksha UP / UDISE+) | Education | Samagra Shiksha UP + UDISE+ KYS | School list & UDISE codes | count / UDISE | District / Block (non-geocoded) | Retrieved `2026-12-03` | Irregular | `752` Samagra rows (`526` unique UDISE); `2,713` district UDISE+ | `222` UDISE codes duplicated; `0` coords; detail endpoint 404 / CAPTCHA | Conditional | District/block only | Cannot map spatially to pilot localities | Contextual | N/A | Static audit reference | **Contextual only** |
| `IND-HC-01` | Hospital Distance-Decay Accessibility | Healthcare | OSM (`osm_healthcare_v1`, `facility_category='hospital'`) | $\sum_{d_i \le 5} \exp(-d_i / 2.5)$ | Decay index (unitless) | Point (`EPSG:4326`) | Snapshot `2026-12-03` | Periodic snapshot | `134` hospitals (`45–85` within 5 km) | `4.5%` unnamed (`6/134`); `92.5%` no ownership; `98.5%` no beds | Conditional | Geodesic proxy; `Mohan Nagar` `Low` | OSM omits ~11 of 21 checked Ayushman pilot hospitals or uses alternate names; no bed/ICU quality | Higher is better | Hyperbolic saturation $100 \cdot A / (A + A_{50})$ with $A_{50} = 10.0$ | Latest verified snapshot (max age 12 mo) | **Eligible with documented limitations** |
| `IND-HC-02` | Clinic Distance-Decay Accessibility | Healthcare | OSM (`facility_category='clinic'`) | $\sum_{d_i \le 5} \exp(-d_i / 1.5)$ | Decay index (unitless) | Point (`EPSG:4326`) | Snapshot `2026-12-03` | Periodic snapshot | `66` clinics (`22–42` within 5 km) | `1.5%` unnamed (`1/66`); `93.9%` no ownership; `100%` no capacity | Conditional | Geodesic proxy; `Mohan Nagar` `Low` | Kept strictly separate from hospitals; OSM completeness varies across sectors | Higher is better | Hyperbolic saturation $100 \cdot A / (A + A_{50})$ with $A_{50} = 3.0$ | Latest verified snapshot (max age 12 mo) | **Eligible with documented limitations** |
| `IND-HC-03` | Pharmacy Accessibility | Healthcare | OSM (`facility_category='pharmacy'`) | Count / distance `<= 5 km` | count / km | Point (`EPSG:4326`) | Snapshot `2026-12-03` | Snapshot | `32` total (`0` `<=1 km` in 3/5 localities; `0` `<=3 km` Mohan Nagar) | Severe OSM under-mapping | Incomplete | Geodesic proxy | Reflects mapping effort gap, not physical absence of chemists | Higher is better | Excluded | Snapshot | **Not currently eligible** |
| `IND-HC-04` | Doctors, Health Centres, Dentists & Diagnostic Labs | Healthcare | OSM (`doctors`, `centre`, `dentist`, `diagnostic_laboratory`) | Count / distance `<= 5 km` | count / km | Point (`EPSG:4326`) | Snapshot `2026-12-03` | Snapshot | `20` doctors, `9` centres, `8` dentists, `5` labs (`0` labs in 4/5 localities) | Sparse OSM tagging | Conditional | Geodesic proxy | Too sparse/unevenly mapped for independent V1 scoring weights | Contextual | N/A | Snapshot | **Contextual only** |
| `IND-HC-05` | Healthcare Overlapping Band Counts (`1/3/5 km`) & Nearest Distance | Healthcare | OSM (`hospital`, `clinic`) | Count in `1/3/5 km`; min `d` | count / km | Point (`EPSG:4326`) | Snapshot `2026-12-03` | Snapshot | `100%` of `hospital`/`clinic` | None | Verified math | Geodesic proxy | Correlated ($r = 0.721$ hosp 1 vs 3 km; $r = -0.850$ hosp 1 km vs nearest) | N/A | Retired from scoring weights | Snapshot | **Not currently eligible** *(as separate scored inputs)* |
| `IND-HC-06` | Official Healthcare Directories (MoHFW, Ayushman PDF, NIC, ABDM) | Healthcare | MoHFW `2024–25`, Ghaziabad NIC / Ayushman `2025`, ABDM | Empanelled list / district totals | count / list | District / Pincode | `2024–2025` | Annual / irregular | `92` Ayushman HOSP IDs; `3` DH, `5` CHC, `69` PHC, `234` SC | Non-geocoded; ABDM search CAPTCHA-gated | Conditional / Deferred | District / address text | Reference cross-check only; cannot compute locality distances directly | Contextual | N/A | Reference audit | **Contextual only** |
| `IND-GRN-01` | Sentinel-2 Vegetated Cover Fraction (`NDVI > 0.20`, `1.5 km` buffer) | Green Environment | Copernicus Sentinel-2 L2A (`sentinel2_ndvi_v1`) | `%` of 10 m pixels with `NDVI > 0.20` | `%` (`0–100`) | `1.5 km` circular buffer (`EPSG:32643`, `71,651` px) | Fixed Post-Monsoon window (sample `2026-11-29`, `PB 5.13`) | Seasonal scene / composite | `100%` valid pixels (`0.0%` masked clouds) across all 5 localities | `0%` missing on `2026-11-29` | Conditional | Buffer proxy around point; `Mohan Nagar` `Low` | Captures total biomass (including private lawns & Pratap Vihar's `21.84%` grass/cropland), not public park access | Higher is better | Absolute urban vegetation anchor `[0%, 60%]` -> `0–100` (`min(100, pct / 60 * 100)`) | Fixed post-monsoon (`Oct 15–Nov 30`) `PB >= 4.00` cloud-free (`<15%`) single-window rule | **Eligible with documented limitations** |
| `IND-GRN-02` | Sentinel-2 Mean/Median NDVI & Dense Vegetation (`NDVI > 0.30`) | Green Environment | Copernicus Sentinel-2 L2A | Mean/median NDVI; `% > 0.30` | index / `%` | `1.5 km` buffer (`EPSG:32643`) | `2021-10-11`, `2025-04-08`, `2026-11-29` | Seasonal | `15` locality-scene rows | `0%` on `2026-11-29` | Conditional | Buffer proxy | Collinear with `IND-GRN-01` ($r = 0.993\text{–}0.995$); `PB 3.0` (`2021`) has `-1000` DN baseline shift vs `PB 5.x` | Higher is better | Excluded from scoring weights to avoid duplicate vegetation signal | Fixed post-monsoon | **Contextual only** |
| `IND-GRN-03` | ESA WorldCover 10 m Land-Cover Mix | Green Environment | ESA WorldCover (`2021`) | `%` Tree, Grass, Crop, Built-up | `%` | `1.5 km` buffer (`EPSG:32643`) | `2020`–`2021` (static) | Static | `100%` across 5 localities | None for 2021 | Verified (`2021`) | Buffer proxy | Static `2021` baseline (`5` years old vs `2026-12-01`) | Contextual | N/A | Static context | **Contextual only** |
| `IND-GRN-04` | OSM Mapped Parks & Gardens (`park`, `garden`, `recreation_ground`) | Green Environment | OSM Overpass (`osm_green_spaces_v1`) | Mapped park features & area in `1.5 km` | count / `%` area / decay | Point / Polygon (`EPSG:4326`) | Snapshot `2026-12-05` | Periodic snapshot | `524` park/garden/rec features (`9–86` parks in `1.5 km`) | **`area_sqm` is `0/565` (`100%` missing) in DB**; `76%` unnamed | Conditional | Geodesic proxy; `Mohan Nagar` `Low` | Point-count decay rewards pocket-park fragmentation (`86` parks = `2.82%` area in Vasundhara vs `42` = `6.07%` in Indirapuram); mapping effort varies | Higher is better | Deferred until `area_sqm` ingested in DB & polygon-area weighted | Latest verified snapshot | **Contextual only** *(unlock via `area_sqm` ingestion)* |
| `IND-TRN-01` | Operational Metro Station Accessibility (Distance-Decay) | Operational Transit | OSM (`osm_transit_stations_v1`) + DMRC (`INFRA-01..03`) | $\sum_{d_i \le 10} \exp(-d_i / 1.5)$ | Decay index (unitless) | Point (`EPSG:4326` -> geodesic) | Snapshot `2026-12-06`; status verified `2026-12-06` | Snapshot + agency dates | `33` operational Metro stations (`19–33` within `10 km`) | `0` missing operational status | Verified | Geodesic proxy; `Mohan Nagar` `0.000 km` due to Metro-node proxy | Straight-line distance != walk/last-mile time; excludes proposed `INFRA-08`/`09` | Higher is better | Hyperbolic saturation $100 \cdot A / (A + A_{50})$ with $A_{50} = 1.5$ | Snapshot gated by `actual_operational_date <= score_as_of_date` | **Eligible for V1 scoring** *(with Mohan Nagar `Low`-coord caveat)* |
| `IND-TRN-02` | Operational RRTS (Namo Bharat) Station Accessibility (Distance-Decay) | Operational Transit | OSM (`osm_transit_stations_v1`) + NCRTC (`INFRA-04..05`) | $\sum_{d_i \le 10} \exp(-d_i / 2.5)$ | Decay index (unitless) | Point (`EPSG:4326` -> geodesic) | Snapshot `2026-12-06`; `INFRA-05` open `2026-02-22` | Snapshot + agency dates | `5` operational RRTS stations (`4` within `10 km` per locality) | `0` missing operational status | Verified | Geodesic proxy; `Mohan Nagar` `Low` | Straight-line distance != feeder/walk access | Higher is better | Hyperbolic saturation $100 \cdot A / (A + A_{50})$ with $A_{50} = 0.5$ | Snapshot gated by `actual_operational_date <= score_as_of_date` | **Eligible for V1 scoring** *(with Mohan Nagar `Low`-coord caveat)* |
| `IND-TRN-03` | Operational Expressway & Elevated Road Corridor Proximity | Operational Transit | OSM (`osm_road_corridors_v1`) + `INFRA-06..07` | Geodesic distance to road centerline | `km` | Linestring (`EPSG:4326`) | Snapshot `2026-12-06` | Snapshot | `557` expressway/elevated segments (`26` arterial) | `transit.py` mixes Hindon Elevated into `expressway` | Conditional | Straight-line to centerline != ramp/interchange | Ambiguous directionality (mobility vs noise/pollution); `highway=motorway` vs `trunk` semantic swap in DB | Ambiguous | N/A | Snapshot | **Contextual only** |
| `IND-TRN-04` | Transit Overlapping Band Counts (`3/5 km`) & Nearest Distances | Operational Transit | OSM (`osm_transit_stations_v1`) | Count in `3/5 km`; min `d` | count / km | Point (`EPSG:4326`) | Snapshot `2026-12-06` | Snapshot | `100%` | None | Verified math | Geodesic proxy | Correlated ($r = 0.764$ `3` vs `5 km`; $r = -0.851$ `3 km` vs nearest) | N/A | Retired from scoring weights | Snapshot | **Not currently eligible** *(as separate scored inputs)* |
| `IND-WAT-01` | Locality Water Supply Reliability | Water Availability | GNN / Jal Kal / SLB / India-WRIS | None available at locality level | Hours/day, LPCD, days/week | Locality / Ward | N/A | N/A | `0%` locality supply reliability | `100%` `SOURCE_UNAVAILABLE` | Rejected for V1 | No locality data | Billing portals only; SLB is city-wide; India-WRIS is groundwater only | Higher is better | N/A (Phase 4 placeholder preserved) | N/A | **Planned but unavailable** |
| `IND-PWR-01` | Locality Power Supply Reliability | Power Reliability | PVVNL / UPERC / Vidyut Pravah / NPP | None available at locality level | SAIDI / SAIFI / outage hrs | Locality / Feeder | N/A | N/A | `0%` unplanned/historical feeder logs | `100%` `SOURCE_UNAVAILABLE` | Rejected for V1 | No feeder-to-locality mapping | Daily planned-shutdown PDFs only (no archive, no faults); UPERC is DISCOM-wide | Higher is better | N/A (Phase 4 placeholder preserved) | N/A | **Planned but unavailable** |
| `IND-CRM-01` | Ghaziabad District & Metro City Crime Statistics | Safety / Crime | NCRB (`2014–2022`) + UP SCRB (`2010–2016`) | Reported IPC / SLL case counts | cases / year | District (`1,111`) & Metro City (`144`) | `2010–2022` | Annual | `1,255` rows (`2023–2024` NCRB & `2017–2024` SCRB missing) | `2` rotated PDF tables flagged; `2023+` unavailable | Conditional | District / City only (`0` locality polygons) | Cannot disaggregate to 5 localities; `IPC -> BNS` break Jul 2024; `LL&SA` 2016 break | Lower is better | N/A (macro banner only) | Annual | **Contextual only** |
| `IND-FUT-01` | Proposed Metro Extensions (`INFRA-08`, `INFRA-09`) | Future Infrastructure Potential | Official Register (`official_infra_register_v1`) | Lifecycle status & project-locality links | status / km (`NULL`) | Corridor project (`pending alignment`) | Verified `2026-12-06` | Milestone-driven | `2` proposed projects × `5` localities (`10` impact rows) | `100%` `distance_km = NULL`, `approval_date = NULL`, no GIS geometry | Conditional | Corridor geometry unavailable | DPR pending financial sanction; strictly excluded from Current Quality Score; Future numerical score suppressed per Principle 3.4 | Higher connectivity potential | Future numerical scoring deferred until DPR station coordinates are approved | Milestone-gated (`actual_operational_date IS NULL`) | **Contextual only** *(for Future assessment; **Not currently eligible** for Current Quality)* |
| `IND-PRC-01` | Locality Quarterly Asking Prices | Real Estate (External Check Only) | `99acres` (`99acres_asking_prices_v1`) | Median asking price (`Super Built up Area`) | `₹/sqft` | Locality | `2022-Q1` – `2026-Q4` (`Till Nov 2026`) | Quarterly | `167` of `200` cells (`158` full, `9` partial `2026-Q4`) | `33` missing cells (`Pratap Vihar` `12`, `Mohan Nagar` `21`) | Conditional (`INTERNAL_ONLY`) | Locality | Seller asking quotes != registered transactions; `RESTRICTED_PUBLICATION` (`99acres` license unverified); prohibited as scoring input (Principle 3.2) | N/A (prohibited) | N/A | Quarterly (exclude partial `2026-Q4`) | **Not currently eligible** |
| `IND-PRC-02` | City-Level Housing Price Indices (`NHB RESIDEX`, `RBI HPI`) | Real Estate Macro Context | NHB (`nhb_residex_ghaziabad_v1`), RBI (`rbi_hpi_delhi_v1`) | Quarterly index series | Index (`2017-18=100` / `2010-11=100`) | City (`Ghaziabad` / `Delhi`) | `2018-Q2`–`2025-Q4` (NHB); `2010-Q2`–`2025-Q1` (RBI) | Quarterly | `57` Ghaziabad + `60` Delhi non-null rows | `NHB HPI@Market` `N/A` after `2024-Q3` | Verified (city macro) | City-level only | Prohibited as scoring input (Principle 3.2); RBI Delhi must never be labeled Ghaziabad | N/A (macro only) | N/A | Quarterly | **Contextual only** |
| `IND-PRC-03` | Ghaziabad SRO Circle Rates | Real Estate Valuation | IGRS UP / Ghaziabad NIC (`up_circle_rates_ghaziabad_v1`) | Scanned Hindi schedule PDFs | `₹/sq m` | SRO / road zone | `2024-09-11` & `2025` amendments | Irregular | `0` extracted rows (`circle_rate_series.csv` empty) | `100%` `NOT_YET_COLLECTED` (noisy OCR) | Deferred | SRO / road zone | Requires manual Hindi OCR verification; prohibited as scoring input (Principle 3.2) | N/A (prohibited) | N/A | Irregular | **Planned but unavailable** |

---

## 4. Part C — Domain-by-Domain Indicator Decisions & Normalization Anchors

### C1. Air Quality (`IND-AQI-01`)
- **Station Identity & Geographic Proxy:** Preserve station identity (`station_code`, `aqi_stations.id`) and station-to-locality geodesic distances (`locality_accessibility`):
  - **Indirapuram:** `Indirapuram` station (`1.099 km`, *Reasonable coverage*)
  - **Vasundhara:** `Vasundhara` station (`1.827 km`, *Reasonable coverage*; note `1.58 km` in older `station_coverage.md` came from an exploratory node and is retained only as historical audit evidence)
  - **Vaishali:** `Indirapuram` station (`2.288 km`, *Limited coverage* — shared cluster with Indirapuram; `Vasundhara` is `2.645 km`)
  - **Mohan Nagar:** `Vasundhara` station (`3.302 km`, *Poor coverage* + **`Low` coordinate confidence** metro proxy)
  - **Pratap Vihar:** `Indirapuram` station (`5.055 km`, *Poor coverage (`> 5 km` gap)* — must trigger automatic weak-coverage disclosure and wider sensitivity bounds).
- **Pollutant Scope & Upstream Limitations:** Only the `5` 24-hour pollutants (`PM2.5`, `PM10`, `NO2`, `SO2`, `NH3`) are compatible with CPCB 24H averaging definitions. `24H` `CO` and `O3` are excluded (daily means rather than 8-hour rolling maxima; `MAE = 0.902 mg/m³` and `34.05 µg/m³` against Vasundhara 2022 `1H` data). `Pb` is unavailable (`0` rows). `24H` exports do not expose whether `>= 16` valid hourly readings occurred per station-day; this upstream CPCB CCR trust limitation must remain documented.
- **Official CPCB Breakpoint Table & Daily Sub-Index Calculation:**
  For each station-day with `>= 3` valid pollutants among the 5 approved 24H pollutants and at least one particulate (`PM2.5` or `PM10`), compute sub-index $I_p$ using continuous-interval linear interpolation over official CPCB NAQI concentration breakpoints:
  $$I_p = I_{LO} + \left(\frac{I_{HI} - I_{LO}}{B_{HI} - B_{LO}}\right) \times (C_p - B_{LO})$$

  | CPCB Category | $I_{LO}\text{–}I_{HI}$ | $\text{PM}_{2.5}$ (24h, $\mu\text{g/m}^3$) | $\text{PM}_{10}$ (24h, $\mu\text{g/m}^3$) | $\text{NO}_2$ (24h, $\mu\text{g/m}^3$) | $\text{SO}_2$ (24h, $\mu\text{g/m}^3$) | $\text{NH}_3$ (24h, $\mu\text{g/m}^3$) |
  |---|---|---|---|---|---|---|
  | **Good** | `0–50` | `0–30` | `0–50` | `0–40` | `0–40` | `0–200` |
  | **Satisfactory** | `51–100` *(continuous `50–100`)* | `30–60` | `50–100` | `40–80` | `40–80` | `200–400` |
  | **Moderate** | `101–200` *(continuous `100–200`)* | `60–90` | `100–250` | `80–180` | `80–380` | `400–800` |
  | **Poor** | `201–300` *(continuous `200–300`)* | `90–120` | `250–350` | `180–280` | `380–800` | `800–1200` |
  | **Very Poor** | `301–400` *(continuous `300–400`)* | `120–250` | `350–430` | `280–400` | `800–1600` | `1200–1800` |
  | **Severe** | `401–500` *(continuous `400–500`)* | `250–500` (`>250` tier) | `430–600` (`>430` tier) | `400–800` (`>400` tier) | `1600–3200` (`>1600` tier) | `1800–3600` (`>1800` tier) |

  - **Continuous Float Convention:** Raw `24H` CSV values are continuous floats (e.g., `30.45 µg/m³`). Continuous boundary transitions `(B_{LO}, B_{HI}]` with `[I_{LO}, I_{HI}]` (`50–100`, `100–200`, `200–300`, `300–400`, `400–500`) prevent artificial `1`-point step gaps between discrete integer CPCB print edges (`30` vs `31`).
  - **Above-500 Severe Capping:** Consistent with official CPCB reporting, concentrations exceeding the Severe tier ceiling are capped at **`500`** (`Severe`), while preserving the raw pollutant concentration and an explicit `severe_exceedance_days` count (e.g., in `2025-12-01` to `2026-11-30`, `26/363` days at Vasundhara and `5/364` days at Indirapuram had `PM2.5 > 250 µg/m³`).
  - **Daily Overall AQI:** $\text{AQI}_{\text{day}} = \max(I_{\text{PM2.5}}, I_{\text{PM10}}, I_{\text{NO2}}, I_{\text{SO2}}, I_{\text{NH3}})$, never averaged across pollutants.
- **Normalization Anchor (No 5-Locality Min-Max):**
  Map the equal-season annual CPCB AQI (`AQI_annual`, scale `0–500`) onto `0–100` using fixed CPCB category-anchored piecewise breakpoints (so `Good`/`Satisfactory` receive stronger reward and `Poor`/`Very Poor`/`Severe` compress clearly toward zero, without depending on the 5 pilot localities):
  - `AQI = 0` -> `100`
  - `AQI = 50` (Good ceiling) -> `85`
  - `AQI = 100` (Satisfactory ceiling) -> `70`
  - `AQI = 200` (Moderate ceiling) -> `45`
  - `AQI = 300` (Poor ceiling) -> `20`
  - `AQI = 400` (Very Poor ceiling) -> `5`
  - `AQI >= 500` (Severe ceiling) -> `0`
  *(Piecewise linear interpolation between official CPCB category boundaries; e.g., Indirapuram equal-season mean `209.51` -> `42.6`, Vasundhara `226.39` -> `38.4`.)*
  - **Mandatory Caveat:** Because `CO` (8H) and `O3` (8H) are excluded and `>= 16h` hourly counts are unverified in `24H` exports, published results must label the metric **"V1 5-Pollutant Station AQI Proxy (24H)"**, never an unqualified official 8-pollutant CPCB AQI.

### C2. Education Accessibility (`IND-EDU-01`)
- **Facility Separation:** `education_facilities` (`186` total) contains `school` (`158`), `college` (`20`), `kindergarten` (`6`), and `university` (`2`). Only **`school`** enters V1 numerical scoring (`IND-EDU-01`); `college` and `university` remain `Contextual only`, and `kindergarten` is `Not currently eligible` (`0` mapped in Pratap Vihar & Mohan Nagar).
- **Single Metric per Facility Type:** Use one distance-decay metric (`IND-EDU-01`) rather than weighting overlapping `1 km`, `3 km`, and `5 km` counts (`IND-EDU-05` retired from weights).
- **OSM vs. Official Cross-Check:** Samagra Shiksha UP (`752` district rows across `5` blocks, `526` unique non-null 11-digit UDISE codes, `222` UDISE codes duplicated across `448` rows) has **no coordinates** and `0` verified spatial matches against OSM (`2` substring candidates in `school_cross_source_candidates.csv` were false positives; `1` fuzzy candidate `Shambhu Dayal Global School` at `0.75` similarity in Bhojpur block remains unverified by coordinates). UDISE+ KYS (`2,713` Ghaziabad schools) is CAPTCHA-gated for school-level queries. Therefore, complete school coverage cannot be established from OSM alone, and `IND-EDU-01` is classified **`Eligible with documented limitations`**.

### C3. Healthcare Accessibility (`IND-HC-01`, `IND-HC-02`)
- **Facility Separation:** Keep **`hospital`** (`134` records, `IND-HC-01`) and **`clinic`** (`66` records, `IND-HC-02`) strictly separate in scoring. Keep `pharmacy` (`32` — `Not currently eligible` due to `0` within 1 km in 3/5 localities), `doctors` (`20`), `centre` (`9`), `dentist` (`8`), and `diagnostic_laboratory` (`5`) distinct as `Contextual only`.
- **Single Metric per Selected Category:** Use one distance-decay metric for `hospital` and one for `clinic`; retire overlapping `1/3/5 km` count bands (`IND-HC-05`) from scoring weights.
- **OSM vs. Official Cross-Check:** Cross-checking OSM hospitals against the official *Ayushman Bharat Hospital List, Ghaziabad* (`ghaziabad_ayushman_hospitals_2025.pdf`, `92` HOSP IDs, `36` in pilot pincodes/corridors) showed partial overlap (`Avantika`, `Flores`, `Jeevan Jyoti`, `Kamal`, `Meenakshi`, `Santosh`, `Uttam`, `Medha`, `Shiv Krishna`, plus `Shreya` tagged `clinic` in OSM), while at least `11` named Ayushman pilot-corridor hospitals (`Vasundhara Hospital`, `Le Crest`, `Atlanta Mediworld`, `Amicare`, `Ojus`, `Madhup`, `Khatri`, `Aarogyam`, `Ambay`, `V Care`, `Sai Sanjeevani`) were absent or unidentifiable under those names in OSM. OSM also lacks capacity (`98.5%` missing beds) and ownership (`92.5%` missing). Thus OSM mapping completeness ≠ actual healthcare availability or capacity.

### C4. Green Environment (`IND-GRN-01` vs. `IND-GRN-04`)
- **Two Strictly Separate Evidence Layers:**
  1. **Sentinel-2 L2A Vegetated Cover (`IND-GRN-01` — `Eligible with documented limitations`):** `%` of `10 m` pixels with $\text{NDVI} > 0.20$ inside a standardized `1.5 km` circular buffer (`EPSG:32643`, `71,651` pixels). Use **one** metric (`veg_pct_gt_0_20`) rather than combining `mean_ndvi`, `veg_pct_gt_0_20`, and `dense_veg_pct_gt_0_30` ($r = 0.993\text{–}0.995$).
     - **Normalization Anchor (Absolute Remote-Sensing + Urban-Ecology Threshold, No 5-Locality Min-Max):** In remote sensing literature, $\text{NDVI} > 0.20$ demarcates active green vegetation from impervious urban surfaces/bare soil (`NDVI <= 0.20`). In dense Indo-Gangetic residential wards (`74%–81%` built-up per ESA WorldCover 2021), `60%` vegetated area (`NDVI > 0.20`) within a `1.5 km` residential buffer represents high urban green coverage while `0%` represents zero vegetation. Anchor linearly on `[0%, 60%]` capped at `100`:
       $$S_{\text{ndvi}}(x) = \min\left(100,\; \frac{\text{veg\_pct\_gt\_0\_20}(x)}{60.0} \times 100\right)$$
       *(On `2026-11-29`: Vasundhara `49.02% -> 81.7`, Vaishali `47.76% -> 79.6`, Mohan Nagar `42.77% -> 71.3` [Low proxy], Indirapuram `40.66% -> 67.8`, Pratap Vihar `30.90% -> 51.5`.)*
  2. **OSM Mapped Parks & Gardens (`IND-GRN-04` — `Contextual only` in V1):** Keep strictly separate from Sentinel-2 NDVI; never treat NDVI as accessible park area. Classified `Contextual only` for V1 scoring because (a) `green_spaces.area_sqm` is `NULL` for all `565` DB rows (`0/565`), (b) point-count metrics distort actual park acreage (`Vasundhara` has `86` tiny pocket parks totaling `2.82%` area vs `Indirapuram` `42` larger parks totaling `6.07%` area), and (c) `3 km` OSM green-space counts correlate at $r = 0.944$ with `veg_pct_gt_0_20`. Unlock path for V2: ingest `area_sqm` polygons in PostgreSQL and filter strictly to `park|garden|recreation_ground`.

### C5. Operational Transit (`IND-TRN-01`, `IND-TRN-02`)
- **Operational Scope Only:** Only `INFRA-01` through `INFRA-07` (verified `operational`/`completed` by `actual_operational_date <= score_as_of_date`) enter Current Quality scoring. `INFRA-08` and `INFRA-09` (`proposed`) are strictly excluded.
- **Selected Categories:** Use one distance-decay metric for **Operational Metro (`IND-TRN-01`)** and one for **Operational RRTS (`IND-TRN-02`)**. Expressway and elevated-road corridors (`IND-TRN-03`) remain `Contextual only` because centerline proximity ≠ ramp access, OSM `motorway`/`trunk` ingestion swaps Hindon Elevated vs DME/NH-9 labels, and highway proximity combines mobility benefit with noise/pollution externalities.
- **Mohan Nagar Proxy Artifact:** Because Mohan Nagar's canonical coordinate (`node:6397652318`) is the Mohan Nagar Metro node (`distance_km = 0.000 km`), `IND-TRN-01` must display a `Low` geographic confidence badge and sensitivity range whenever Mohan Nagar is scored.

### C6. Water Availability (`IND-WAT-01` — `Planned but unavailable`)
- **Status:** **Excluded from V1 numerical scoring**; Phase 4 `WaterAvailabilityCard.tsx` placeholder remains visible (`UNAVAILABLE`, never `0`).
- **Required Data Before V2 Eligibility:**
  1. **Supply frequency** (days per week / schedule regularity per locality or municipal zone).
  2. **Supply duration** (hours per day of active pressurized municipal supply).
  3. **Seasonal availability** (summer May–June deficit vs monsoon/winter baseline).
  4. **Source reliability & quality** (municipal Jal Kal / Ganga Water vs private tanker/borewell dependence, TDS/potability compliance).
  5. **Locality-level geographic coverage** (verified GNN zone/ward boundary mapping for Vasundhara Zone vs Mohan Nagar Zone vs Indirapuram GDA).
  6. **Measurement period & provenance** (minimum 12-month historical SCADA/utility log or statistically representative audited household survey with `collected_at` and observation window).

### C7. Power Reliability (`IND-PWR-01` — `Planned but unavailable`)
- **Status:** **Excluded from V1 numerical scoring**; Phase 4 `PowerReliabilityCard.tsx` placeholder remains visible (`UNAVAILABLE`, never `0`).
- **Required Data Before V2 Eligibility:**
  1. **Outage frequency** (SAIFI — System Average Interruption Frequency Index per feeder/locality).
  2. **Outage duration** (SAIDI — System Average Interruption Duration Index, minutes/hours per month).
  3. **Planned vs. unplanned interruptions** (separating PVVNL maintenance shutdowns from grid faults and load-shedding).
  4. **Seasonal variation** (peak summer May–July transformer/feeder stress vs winter).
  5. **Geographic coverage** (verified PVVNL 11 kV/33 kV feeder-to-locality mapping across Ghaziabad divisions).
  6. **Source reliability & archive depth** (automated MDAS `Report 101` / UPERC feeder exports covering >= 12 continuous months; never extrapolate 1-day planned-shutdown PDFs or fabricate reliability percentages).

---

## 5. Part D — Distance-Decay Accessibility Normalization Methodology

### Mathematical Specification
For eligible point-facility categories (`school`, `hospital`, `clinic`, `metro_station`, `rrts_station`), raw accessibility $A_c(x)$ from canonical locality reference point $x$ within maximum search radius $R_{\max}$ is defined using exponential distance decay over **WGS84 ellipsoidal geodesic straight-line distances** $d_i$ (km):

$$A_c(x) = \sum_{i:\; d_i \le R_{\max}} w_i \cdot \exp\left(-\frac{d_i}{d_0}\right)$$

To normalize $A_c(x)$ onto an interpretable `[0, 100)` scale **without depending on the 5-locality minimum or maximum**, V1 adopts an exogenous **hyperbolic half-saturation curve** anchored to planning-standard service benchmarks $A_{50}$ (the accessibility value where $S_c(x) = 50.0$):

$$S_c(x) = 100 \times \frac{A_c(x)}{A_c(x) + A_{50}}$$

### Approved V1 Parameters & Service-Distance Justifications

| Indicator | Category | $w_i$ | $d_0$ (km) | $R_{\max}$ (km) | Half-Saturation $A_{50}$ | Planning / Service-Distance Justification |
|---|---|---:|---:|---:|---:|---|
| `IND-EDU-01` | `school` | `1.0` | `1.5` | `5.0` | `5.0` | URDPFI neighborhood/sector catchment (`0.8–1.5 km` walk/short ride, fading sharply by `5.0 km`, $\exp(-5/1.5) = 0.036$). $A_{50} = 5.0$ represents ~6–8 schools distributed within `1–2.5 km`. |
| `IND-HC-01` | `hospital` | `1.0` | `2.5` | `5.0` | `10.0` | Sub-city/intermediate hospital catchment (URDPFI `2.5–5.0 km` vehicle reach; $d_0 = 2.5\text{ km}$). $A_{50} = 10.0$ reflects a well-served urban ward with ~15–20 mapped facilities within `5 km`. |
| `IND-HC-02` | `clinic` | `1.0` | `1.5` | `5.0` | `3.0` | Primary outpatient neighborhood reach (`1.5 km` characteristic decay). $A_{50} = 3.0$ corresponds to ~4–5 mapped clinics within `1–2.5 km`. |
| `IND-TRN-01` | `metro_station` | `1.0` | `1.5` | `10.0` | `1.5` | Metro TOD / last-mile feeder catchment (`0.8–1.5 km` core, $d_0 = 1.5\text{ km}$). $A_{50} = 1.5$ corresponds to ~2 stations within `1.0–1.5 km` or 1 very close station plus feeder connections. |
| `IND-TRN-02` | `rrts_station` | `1.0` | `2.5` | `10.0` | `0.5` | Regional rapid rail inter-station spacing (`4–6 km`; wider `2.5 km` feeder catchment). $A_{50} = 0.5$ corresponds to 1 RRTS station at `~1.7 km` (`exp(-1.73/2.5) = 0.50`). |

### Mandatory Spatial Disclosure & V2 Fallback
- **Point-Distance Only:** All $d_i$ are straight-line WGS84 geodesic distances from `validated_localities.json` reference points; they **must never** be described as road-network travel time, walking minutes, or congestion-adjusted commute time.
- **Sensitivity Testing & Wider Reference Population:** If $A_{50}$ anchors require empirical recalibration in Phase 5.2+ or V2, calibration must draw from a **wider Ghaziabad/NCR locality reference set (`n >= 30` wards/localities)** processed from the identical OSM/PostGIS pipeline — never from the 5 pilot localities alone.

---

## 6. Part E — Temporal Aggregation & Seasonality

### 1. Air Quality (`IND-AQI-01`) — Multi-Season NCR Methodology
NCR air pollution exhibits a ~4x seasonal swing across monsoon washout and winter thermal inversions (e.g., `Indirapuram` `PM2.5` 2021–2026 mean: `32.32 µg/m³` Monsoon vs `129.83 µg/m³` Winter; `Vasundhara`: `38.74 µg/m³` Monsoon vs `150.56 µg/m³` Winter). Neither a latest-day reading nor an unqualified day-weighted annual mean is acceptable (a simple day-weighted mean over-weights 4-month Monsoon `122` days over 2-month Post-Monsoon `61` days by 2:1).

- **Approved V1 Seasons (India Meteorological Department / NCR convention):**
  1. **Winter:** December–February (`DJF`, 90–91 calendar days)
  2. **Pre-monsoon:** March–May (`MAM`, 92 calendar days)
  3. **Monsoon:** June–September (`JJAS`, 122 calendar days)
  4. **Post-monsoon:** October–November (`ON`, 61 calendar days)
- **Approved V1 Aggregation Window:** Trailing 12-month complete 4-season cycle ending at `2026-11-30` (`2025-12-01` to `2026-11-30`), ensuring every season is represented without partial-year bias (note: calendar-year `2026` only goes to Nov 30 and misses Dec 2026).
- **Minimum Seasonal Coverage Rule:** A season summary is valid only if **>= 75% of calendar days** in that season have eligible daily AQI values (i.e., `>= 68/90` DJF, `>= 69/92` MAM, `>= 92/122` JJAS, `>= 46/61` ON). An annual multi-season summary is valid **only if all 4 seasons pass the 75% threshold**; otherwise, mark `INSUFFICIENT_COVERAGE` and suppress the composite AQI score (this automatically prevents sparse 2026 stations such as `Wave City` `22.46%` or `Dasna Dehat` `19` days from producing misleading annual scores).
- **Equal-Season Annual Formula & Mandatory Seasonal Profile:**
  $$\text{AQI}_{\text{annual}} = \frac{1}{4}\left(\overline{\text{AQI}}_{\text{DJF}} + \overline{\text{AQI}}_{\text{MAM}} + \overline{\text{AQI}}_{\text{JJAS}} + \overline{\text{AQI}}_{\text{ON}}\right)$$
  Verified on trailing 12M (`2025-12-01`–`2026-11-30`) core stations:
  - **Indirapuram** (`364/365` eligible days): DJF `325.22` (`71.1%` days > 300), MAM `187.60`, JJAS `109.48`, ON `215.76` -> **Equal-season mean = `209.51`** (vs simple day-weighted `200.38`).
  - **Vasundhara** (`363/365` eligible days): DJF `348.25` (`78.9%` days > 300), MAM `188.64`, JJAS `123.19`, ON `245.50` -> **Equal-season mean = `226.39`** (vs simple day-weighted `215.88`).
  - Every published AQI score **must** attach the 4 seasonal means and `% Very Poor / Severe days (> 300)` so a moderate annual average never hides acute winter/post-monsoon exposure.

### 2. Sentinel-2 NDVI (`IND-GRN-01`) — Fixed Seasonal Window
- **Selected Window:** **Post-Monsoon (`October 15 – November 30`)** using Copernicus Sentinel-2 L2A under **`Processing Baseline >= 4.00`** (`-1000` DN offset harmonized) and **`< 15%` scene cloud / `< 5%` masked buffer cloud**.
- **Rationale:** Post-monsoon captures stable active urban canopy and irrigated park vegetation after monsoon rains while avoiding monsoon cloud contamination (`Jun–Sep`) and pre-monsoon dry-heat grass senescence (`Apr–May`).
- **Rule:** Never mix scenes from different seasons (`2025-04-08` Summer) or incompatible processing baselines (`2021-10-11` `PB 3.0`) in cross-locality comparisons. V1 uses the identical `2026-11-29` (`S2C`, `PB 5.13`, `0.0%` masked cloud) observation across all 5 localities.

### 3. Other Domains — Temporal Rules
- **School & Healthcare Inventories (`IND-EDU-01`, `IND-HC-01`, `IND-HC-02`):** Treated as latest point-in-time spatial snapshots (`2026-12-03`), assuming slow physical facility turnover over a 12-month horizon; `collected_at` retained.
- **Operational Transit (`IND-TRN-01`, `IND-TRN-02`):** Status-gated by `actual_operational_date <= score_as_of_date` (`INFRA-01..07` operational as of `2026-02-22`), paired with `2026-12-06` OSM station geometry.
- **Green-Space Mapping (`IND-GRN-04`):** Snapshot `2026-12-05` (`Contextual only`).
- **Future Project Status (`INFRA-08`, `INFRA-09`):** Milestone-gated as of `last_verified_at` (`2026-12-06`); `actual_operational_date IS NULL` keeps them strictly outside Current Quality scoring.

---

## 7. Part F — `score_as_of_date` and Data Staleness Rules

Every Phase 5 score run declares a single **`score_as_of_date`** (for V1 baseline: **`2026-12-01`**). No observation with `observed_date > score_as_of_date` may enter historical scoring. Staleness is evaluated relative to `score_as_of_date`:

| Indicator | Latest Observation in Repo | Max Acceptable Age at `score_as_of_date` | Refresh Frequency | Stale-Data Handling | Eligibility When Stale |
|---|---|---|---|---|---|
| `IND-AQI-01` (CPCB 24H) | `2026-11-30` (`1` day old) | Trailing 12M window must end within `<= 90 days` of `score_as_of_date` | Monthly / Quarterly CPCB CCR sync | Flag `STALE_WINDOW` if end date `> 90 days` old; suppress if `> 180 days` | `Eligible with documented limitations` (`91–180d`); **`Not currently eligible`** (`> 180d`) |
| `IND-GRN-01` (Sentinel-2 NDVI) | `2026-11-29` (`2` days old) | `<= 14 months` (allows latest complete annual Post-Monsoon window) | Annual Post-Monsoon composite | Retain prior year's Post-Monsoon composite up to `14 months` with date badge | `Eligible with documented limitations` (`<= 18 mo` with staleness flag); **`Not currently eligible`** (`> 18 mo`) |
| `IND-EDU-01` (OSM Schools) | `2026-12-03` | `<= 12 months` | Semi-annual / Annual Overpass refresh | Display snapshot date & staleness warning if `> 12 months` | `Eligible with documented limitations` (`12–24 mo`); **`Not currently eligible`** (`> 24 mo`) |
| `IND-HC-01`, `IND-HC-02` (OSM Hospitals/Clinics) | `2026-12-03` | `<= 12 months` | Semi-annual / Annual Overpass refresh | Display snapshot date & staleness warning if `> 12 months` | `Eligible with documented limitations` (`12–24 mo`); **`Not currently eligible`** (`> 24 mo`) |
| `IND-TRN-01`, `IND-TRN-02` (Operational Metro/RRTS) | `2026-12-06` (`INFRA-05` `2026-02-22`) | `<= 12 months` (or on any corridor opening) | Event-driven + Semi-annual | Re-verify agency opening dates before every run | `Eligible with documented limitations` (`12–24 mo`); **`Not currently eligible`** (`> 24 mo`) |
| `IND-CRM-01` (NCRB / UP SCRB) | `2022-12-31` (`~4` yrs old) | `<= 24 months` for current context | Annual (delayed upstream) | Already `Contextual only` with explicit `2023–2024 missing` & `IPC->BNS` banner | Remains `Contextual only` (never enters V1 score) |
| `IND-FUT-01` (`INFRA-08`, `INFRA-09`) | `2026-12-06` verified | `<= 6 months` agency verification | Quarterly / Milestone | Re-check GDA/DMRC DPR status before any Future update | `Contextual only` until DPR geometry approved |

---

## 8. Part G — Correlation & Double-Counting Review

Empirical correlation audit across the 5 pilot localities (`backend/app/geospatial/` DB outputs) confirms strong within-domain redundancy:

1. **Education Bands (`1/3/5 km` & nearest):** `school_3km` vs `school_5km` ($r = 0.930$); `school_1km` vs `nearest_school_km` ($r = -0.960$); `school_3km` vs `nearest_school_km` ($r = -0.801$).
   - **Control:** Retire `1/3/5 km` counts and nearest distance from scoring inputs; use **only `IND-EDU-01`** (exponential distance-decay on `facility_type = 'school'`).
2. **Healthcare Bands (`1/3/5 km` & nearest):** `hospital_1km` vs `hospital_3km` ($r = 0.721$); `hospital_1km` vs `nearest_hospital_km` ($r = -0.850$); `clinic_1km` vs `clinic_3km` ($r = 0.790$).
   - **Control:** Retire count bands from scoring inputs; use **one** distance-decay metric for `hospital` (`IND-HC-01`) and **one** separate distance-decay metric for `clinic` (`IND-HC-02`).
3. **Transit Bands (`3/5 km` & nearest):** `metro_3km` vs `metro_5km` ($r = 0.764$); `metro_3km` vs `nearest_metro_km` ($r = -0.851$).
   - **Control:** Retire band counts from scoring inputs; use **one** distance-decay metric for `metro_station` (`IND-TRN-01`) and **one** for `rrts_station` (`IND-TRN-02`).
4. **Green Environment Collinearity:** `mean_ndvi`, `veg_pct_gt_0_20`, and `dense_veg_pct_gt_0_30` exhibit near-unit correlation ($r = 0.993\text{–}0.995$). Furthermore, `osm_green_spaces_3km` correlates strongly with `veg_pct_gt_0_20` ($r = 0.944$; vs `1.5 km` $r = 0.687$).
   - **Control:** Use **only `IND-GRN-01` (`veg_pct_gt_0_20`)** for V1 numerical scoring; keep `mean_ndvi`, `dense_veg_pct_gt_0_30`, and `IND-GRN-04` (OSM parks) strictly `Contextual only` in V1.
5. **Remaining Inter-Domain Structural Correlates (Documented, Not Eliminated):** Dense planned urban sectors (`Vaishali`, `Vasundhara`, `Indirapuram`) naturally exhibit co-occurring school, clinic, and metro density relative to peripheral/developing `Pratap Vihar`. Domain weights in Phase 5.2+ must avoid overweighting facility-density domains relative to environmental quality (`AQI`, `Green Cover`).

---

## 9. Part H — OSM Completeness & External Cross-Checks

OSM feature counts reflect community mapping effort alongside physical infrastructure density and must never be presented as complete official censuses:

1. **Schools (OSM `186` vs. Samagra Shiksha UP `752` & UDISE+ `2,713`):**
   - **OSM inventory:** `158` `school`, `20` `college`, `6` `kindergarten`, `2` `university`. `24.1%` (`38/158`) of schools lack a `name` tag, `82.9%` lack `ownership`, `93.7%` lack `education_level`.
   - **External cross-check:** Samagra Shiksha UP (`samagra_shiksha_ghaziabad_schools.json`, `752` rows across `5` district blocks) contains `526` unique non-null 11-digit UDISE codes (`222` UDISE codes duplicated across `448` rows between `Bhojpur` and `Nagar Ghaziabad`, `4` null UDISE) and **zero coordinates**. Automated matching against OSM yielded `2` false-positive substring matches (`SARA`, `SHYAM PARK`) and `1` unverified fuzzy candidate (`Shambhu Dayal Global School` vs `SHAMBHU DAYAL INT.COL.`, `0.75`, `Bhojpur`). UDISE+ KYS (`2,713` Ghaziabad schools) is CAPTCHA-gated.
   - **Conclusion:** **`0` verified cross-source spatial matches.** Full validation of OSM school completeness is not possible without geocoded UDISE+ coordinates.
2. **Healthcare (OSM `274` vs. Ayushman Bharat `92` & NIC / MoHFW):**
   - **OSM inventory:** `134` `hospital`, `66` `clinic`, `32` `pharmacy`, `20` `doctors`, `9` `centre`, `8` `dentist`, `5` `diagnostic_laboratory`. `94.9%` missing `ownership`, `99.3%` missing `capacity` (`beds`). Pharmacy (`0` within 1 km of 3/5 localities) and kindergarten (`0` in 2/5 localities) counts clearly under-represent real supply due to OSM mapping gaps.
   - **External cross-check:** *Ayushman Bharat Hospital List, Ghaziabad* (`ghaziabad_ayushman_hospitals_2025.pdf`, `92` HOSP IDs, `36` in pilot pincodes/corridors) matched ~`10` of `21` spot-checked pilot hospitals in OSM (`Avantika`, `Flores`, `Jeevan Jyoti`, `Kamal`, `Meenakshi`, `Santosh`, `Uttam`, `Medha`, `Shiv Krishna`, plus `Shreya` categorized as `clinic` in OSM), whereas `11` named Ayushman pilot hospitals (`Vasundhara Hospital`, `Le Crest`, `Atlanta Mediworld`, `Amicare`, `Ojus`, `Madhup`, `Khatri`, `Aarogyam`, `Ambay`, `V Care`, `Sai Sanjeevani`) were absent or unidentifiable under those names in OSM. MoHFW `2024–25` and ABDM UP (`2,500` HFR) provide district totals only; ABDM HFR search is CAPTCHA-gated.
   - **Conclusion:** OSM captures major hospital clusters well enough for relative spatial accessibility with caveats, but misses multiple empanelled private hospitals and mis-categorizes or omits smaller clinics/pharmacies.
3. **Operational Transit (OSM `38` stations vs. DMRC / NCRTC Register):**
   - Verified `32` Delhi Metro + `1` Aqua Line + `5` RapidX/RRTS operational stations against `INFRA-01..05` official opening dates with `0` phantom/proposed stations admitted into `transit_infrastructure`.

---

## 10. Part I — Future Infrastructure Inventory Verification (`INFRA-01` to `INFRA-09`)

Reconciled `backend/research/infrastructure/data/raw/official/projects_register.csv` directly against PostgreSQL `infrastructure_projects` and `project_locality_impact`:

| Code | Project Name | Type | CSV Status | DB Status | `actual_operational_date` | `score_bucket` | Verified Disposition |
|---|---|---|---|---|---|---|---|
| `INFRA-01` | DMRC Blue Line (Yamuna Bank–Vaishali) | Metro | `Operational` | `operational` | `2011-07-14` | `Current` | **Verified Operational** — active in Current Quality (`IND-TRN-01`) |
| `INFRA-02` | DMRC Red Line Ext. (Dilshad Garden–Shaheed Sthal) | Metro | `Operational` | `operational` | `2019-03-08` | `Current` | **Verified Operational** — active in Current Quality (`IND-TRN-01`) |
| `INFRA-03` | DMRC Blue Line Ext. (Noida City Centre–Electronic City) | Metro | `Operational` | `operational` | `2019-03-09` | `Current` | **Verified Operational** — active in Current Quality (`IND-TRN-01`) |
| `INFRA-04` | Namo Bharat RRTS Priority (Sahibabad–Duhai) | RRTS | `Operational` | `operational` | `2023-10-20` | `Current` | **Verified Operational** — active in Current Quality (`IND-TRN-02`) |
| `INFRA-05` | Namo Bharat RRTS Full 82.15 km Corridor | RRTS | `Operational` | `operational` | `2026-02-22` | `Current` | **Verified Operational** (`2026-02-22 <= 2026-12-01` `score_as_of_date`) — active in Current Quality (`IND-TRN-02`) |
| `INFRA-06` | Hindon Elevated Road (UP Gate–Raj Nagar Ext.) | Elevated Road | `Completed` | `operational` | `2018-03-30` | `Current` | **Verified Operational** — contextual road corridor (`IND-TRN-03`) |
| `INFRA-07` | Delhi–Meerut Expressway (NH-9 / DME) | Expressway | `Completed` | `operational` | `2021-04-01` | `Current` | **Verified Operational** — contextual road corridor (`IND-TRN-03`) |
| `INFRA-08` | Ghaziabad Metro Ext. (Noida Electronic City–Sahibabad via Indirapuram) | Metro | `Proposed` | `proposed` | `NULL` (`Pending sanction`) | `Future` | **Verified Proposed** — DPR pending; `distance_km = NULL`, no GIS geometry; excluded from Current Quality |
| `INFRA-09` | Ghaziabad Metro Ext. (Vaishali–Mohan Nagar / Gokulpuri) | Metro | `Proposed` | `proposed` | `NULL` (`Pending sanction`) | `Future` | **Verified Proposed** — DPR pending; `distance_km = NULL`, no GIS geometry; excluded from Current Quality |

**Future Infrastructure Potential Assessment Rule:** Because `INFRA-08` and `INFRA-09` remain at `proposed` status with `approval_date = NULL`, `distance_km = NULL` across all `10` rows in `project_locality_impact`, and `has_verified_geometry = false`, publishing a numerical Future Infrastructure Score in V1 would violate Principle 3.4 (Score Suppression) and Principle 3.6 (Avoid False Precision). Accordingly, V1 Future Infrastructure Potential is **suppressed as a numerical score** and presented strictly as structured qualitative pipeline context until official DPR alignment and station coordinates are sanctioned.

---

## 11. Task 5.2 — Methodology Design Workshop & `V0.1` Freeze

### A. Joint Workshop Record
- **Basis:** Conducted on the completed Task 5.1 evidence inventory (Sections 2–10 above) and live PostgreSQL/PostGIS empirical checks.
- **Participants & Epistemic Boundary:** Joint product/engineering alignment between Developer 1 and Developer 2. Per Task 5.2 governance, a discussion between two developers is **not** independent expert validation and does not constitute a formal AHP or statistically representative weight derivation.

---

## 12. Part B — Frozen Scoring Hierarchy

### 1. Current Neighbourhood Quality Score Hierarchy (5 Stages)
1. **Stage 1 — Raw Eligible Indicators (`7` indicators across `5` covered domains):**
   - `IND-AQI-01`: CPCB 5-pollutant 24H station observations (`PM2.5`, `PM10`, `NO2`, `SO2`, `NH3`).
   - `IND-GRN-01`: Copernicus Sentinel-2 L2A `10 m` Post-Monsoon `% pixels NDVI > 0.20` (`1.5 km` `EPSG:32643` buffer).
   - `IND-EDU-01`: OSM `school` geodesic distances (`<= 5.0 km`).
   - `IND-HC-01`: OSM `hospital` geodesic distances (`<= 5.0 km`).
   - `IND-HC-02`: OSM `clinic` geodesic distances (`<= 5.0 km`).
   - `IND-TRN-01`: OSM operational `metro_station` geodesic distances (`<= 10.0 km`, `INFRA-01..03`).
   - `IND-TRN-02`: OSM operational `rrts_station` geodesic distances (`<= 10.0 km`, `INFRA-04..05`).
2. **Stage 2 — Indicator Transformations:**
   - `IND-AQI-01`: Daily CPCB max-operator sub-index (`>= 3` pollutants incl. PM), aggregated via equal-weight 4-season mean (`DJF`, `MAM`, `JJAS`, `ON`) over `2025-12-01`–`2026-11-30`.
   - `IND-GRN-01`: Cloud-free (`< 15%`) Post-Monsoon (`PB >= 4.00`) vegetated pixel percentage (`veg_pct_gt_0_20`).
   - `IND-EDU-01`, `IND-HC-01`, `IND-HC-02`, `IND-TRN-01`, `IND-TRN-02`: Exponential distance decay $A_c(x) = \sum_{d_i \le R_{\max}} w_i \exp(-d_i / d_0)$.
3. **Stage 3 — Normalized Indicator Values (`0–100` scale):**
   - `IND-AQI-01`: CPCB category-anchored piecewise linear inversion (`0`->`100`, `50`->`85`, `100`->`70`, `200`->`45`, `300`->`20`, `400`->`5`, `>=500`->`0`).
   - `IND-GRN-01`: Absolute linear capped `[0%, 60%]` -> `[0, 100]`.
   - Accessibility (`EDU`, `HC`, `TRN`): Hyperbolic half-saturation $100 \cdot A_c(x) / (A_c(x) + A_{50})$.
4. **Stage 4 — Approved Domain Aggregation (`5` Domains):**
   - **Air Quality ($D_{\text{AQI}}$):** $1.00 \times S_{\text{IND-AQI-01}}$
   - **Operational Transit ($D_{\text{TRN}}$):** $0.65 \times S_{\text{IND-TRN-01}} + 0.35 \times S_{\text{IND-TRN-02}}$
   - **Healthcare Accessibility ($D_{\text{HC}}$):** $0.65 \times S_{\text{IND-HC-01}} + 0.35 \times S_{\text{IND-HC-02}}$
   - **Education Accessibility ($D_{\text{EDU}}$):** $1.00 \times S_{\text{IND-EDU-01}}$
   - **Green Environment ($D_{\text{GRN}}$):** $1.00 \times S_{\text{IND-GRN-01}}$
5. **Stage 5 — Overall Current Neighbourhood Quality Score:**
   - $Q_{\text{current}}(x) = 0.25\,D_{\text{AQI}} + 0.25\,D_{\text{TRN}} + 0.20\,D_{\text{HC}} + 0.15\,D_{\text{EDU}} + 0.15\,D_{\text{GRN}}$, presented as a rounded central score + scenario sensitivity range + tier/band (Section 15).

### 2. Independent Future Infrastructure Potential Hierarchy (4 Stages)
1. **Stage 1 — Official Lifecycle Register:** `infrastructure_projects` (`INFRA-08`, `INFRA-09`), strictly excluding operational `INFRA-01..07`.
2. **Stage 2 — Approval & DPR Gate:** Must achieve `approved`, `land_acquisition`, `under_construction`, or `testing` with verified `approval_date`.
3. **Stage 3 — Corridor GIS & Geodesic Distance Gate:** Must possess verified station/corridor `EPSG:4326` geometry and non-null `project_locality_impact.distance_km`.
4. **Stage 4 — Future Potential Score / Suppression Gate:** Because `INFRA-08` and `INFRA-09` fail Stages 2 and 3 in V1 (`status = 'proposed'`, `distance_km = NULL`), **V0.1 freezes Future Infrastructure numerical scoring as `SCORE_SUPPRESSED`** and displays structured qualitative project/DPR context only.

---

## 13. Part C — Missingness, Coverage & Renormalization Decisions (Locked Before Weights)

Per the mandatory ordering rule, all missingness and coverage rules below were fixed **before** finalizing domain weights:

1. **Zero-Imputation Ban & Missingness States:** None of the 8 missingness states (`NO_OBSERVATIONS`, `SOURCE_UNAVAILABLE`, `INSUFFICIENT_COVERAGE`, `UNCERTAIN_GEOGRAPHIC_REFERENCE`, `NOT_YET_COLLECTED`, `NOT_APPLICABLE`, `RESTRICTED_PUBLICATION`, `INVALID_OBSERVATION`) may ever be coerced to `0`. A missing indicator never lowers a locality's numerical score by substituting zero.
2. **Mandatory vs. Optional Scope:**
   - **Mandatory Domains (`2`):** `Air Quality` (`IND-AQI-01`) and `Green Environment` (`IND-GRN-01`). If either fails eligibility/coverage, the **overall score is SUPPRESSED** (`SCORE_SUPPRESSED` / `INSUFFICIENT_EVIDENCE`).
   - **Minimum Overall Coverage:** At least **`4 of 5` V1 domains (`>= 80%`)** and **`5 of 7` eligible indicators (`>= 71%`)** must pass eligibility.
   - **Multi-Indicator Domain Mandates:** Within `Healthcare`, `IND-HC-01` (`hospital`) is mandatory while `IND-HC-02` (`clinic`) is supporting; within `Operational Transit`, `IND-TRN-01` (`metro_station`) is mandatory while `IND-TRN-02` (`rrts_station`) is supporting.
3. **Domain Minimum Coverage Thresholds:**
   - **AQI:** All `4` meteorological seasons (`DJF`, `MAM`, `JJAS`, `ON`) must each have `>= 75%` valid station-days, and nearest station distance must be `<= 10.0 km` (`<= 5.0 km` full coverage; `5.01–10.0 km` triggers `SCORE_AVAILABLE_WITH_LIMITATIONS`; `> 10.0 km` fails coverage and suppresses AQI).
   - **Green Environment:** `>= 85%` unmasked valid pixels (`<= 15%` cloud) within the `1.5 km` buffer during the locked Post-Monsoon window (`PB >= 4.00`).
   - **Spatial Accessibility (`EDU`, `HC`, `TRN`):** Valid canonical locality reference coordinate required. `Low` coordinate confidence (`Mohan Nagar`) triggers `SCORE_AVAILABLE_WITH_LIMITATIONS` (`UNCERTAIN_GEOGRAPHIC_REFERENCE`) with spatial perturbation sensitivity range rather than score suppression; `unknown`/missing coordinates suppress all spatial scores.
4. **Weight Renormalization Rules & Semantic Impact:**
   - **Structural Exclusions (`Water`, `Power`):** Carry **`0` weight** in the V1 denominator. They are **not** treated as missing indicators renormalized per locality; every locality is evaluated against the identical 5-domain V1 scope.
   - **Mandatory Domains (`AQI`, `Green`):** **Renormalization is strictly forbidden** if a mandatory domain is missing — the overall score must be suppressed.
   - **Single Non-Mandatory Domain Missing (`EDU`, `HC`, or `TRN`, while `>= 4/5` domains remain valid):** Proportional weight renormalization ($w'_j = w_j / \sum_{k \in \text{avail}} w_k$) is permitted **only** with a mandatory `SCORE_AVAILABLE_WITH_LIMITATIONS` flag.
   - **How Renormalization Changes Weight Meaning:** Dropping one non-mandatory domain redistributes its weight proportionally across the remaining 4 domains (e.g., omitting `Education` (`0.15`) scales remaining weights by `1 / 0.85 = 1.1765x`, increasing `AQI` and `Transit` from `0.25` to `0.294` each). Therefore, a renormalized score is no longer directly comparable as a 5-domain composite and must display an explicit `4 of 5 domains covered (renormalized)` badge.
   - **Supporting Sub-Indicator Missing (`clinic` or `rrts_station`):** Intra-domain weight shifts to `1.00` on the mandatory primary sub-indicator (`hospital` or `metro_station`) with a `LIMITED_DOMAIN_COVERAGE` disclosure.

---

## 14. Part D & E — V1 Weighting Approach & Confirmed Normalization

### 1. Weighting Basis & Mandatory Label
- **Selected Option:** **Option 2 — Literature-Informed Priors** (documented in detail in [docs/phase5_literature_and_survey_notes.md](phase5_literature_and_survey_notes.md), drawing on MoHUA *Ease of Living Index*, MoHUA *URDPFI Guidelines* / NCRPB, WHO *Air Quality Guidelines 2021* & *Urban Green Spaces Brief*, and TOD / Hansen gravity decay). Option 1 (20–30 homebuyer priority survey) was **not** executed in V0.1 and zero survey data was fabricated; an unexecuted survey protocol is preserved for optional V1.1 refinement.
- **Official V1 Weight Label:** **`V1 survey/literature-informed weights`** (explicitly prohibited from being labeled *expert validated*, *statistically representative*, *scientifically proven*, or *universally applicable*).
- **Frozen V0.1 Weights:**
  - `Air Quality` (`0.25`) -> `IND-AQI-01` (`1.00`)
  - `Operational Transit` (`0.25`) -> `IND-TRN-01` Metro (`0.65`, effective `0.1625`) + `IND-TRN-02` RRTS (`0.35`, effective `0.0875`)
  - `Healthcare Accessibility` (`0.20`) -> `IND-HC-01` Hospital (`0.65`, effective `0.13`) + `IND-HC-02` Clinic (`0.35`, effective `0.07`)
  - `Education Accessibility` (`0.15`) -> `IND-EDU-01` School (`1.00`)
  - `Green Environment` (`0.15`) -> `IND-GRN-01` Sentinel-2 `NDVI > 0.20` (`1.00`)

### 2. Confirmed Normalization Specification (Re-Affirming Task 5.1)
All Task 5.1 anchors (Sections 4–7 above) are frozen into `V0.1`:
- **CPCB AQI (`IND-AQI-01`):** 5 verified 24H pollutants, official CPCB concentration breakpoints (`0–500`, continuous float boundaries, capped at `500` with exceedance day count), equal 4-season mean (`2025-12-01`–`2026-11-30`), piecewise-inverted to `[0, 100]`.
- **NDVI (`IND-GRN-01`):** `veg_pct_gt_0_20` in `1.5 km` buffer under fixed Post-Monsoon `PB >= 4.00` (`2026-11-29`), linearly mapped `[0%, 60%] -> [0, 100]` capped at `100`.
- **Accessibility (`IND-EDU-01`, `IND-HC-01`, `IND-HC-02`, `IND-TRN-01`, `IND-TRN-02`):** Exponential distance decay with `w = 1.0`, `d0 = {1.5, 2.5, 1.5, 1.5, 2.5} km`, `R_max = {5, 5, 5, 10, 10} km`, and hyperbolic saturation $100 \cdot A / (A + A_{50})$ with `A50 = {5.0, 10.0, 3.0, 1.5, 0.5}`.
- **Invalid & Stale Data:** Invalid observations (`24H CO/O3`, negative values) are rejected/quarantined at ingestion; stale observations follow Section 7 rules (`> 90d` AQI flagged, `> 180d` suppressed; `> 14 mo` NDVI flagged, `> 18 mo` suppressed; `> 12 mo` OSM flagged, `> 24 mo` suppressed).

---

## 15. Part F — Score Presentation & Scenario Sensitivity Range

Public-facing Current Quality results must **never** display decimal scores such as `57.42`. Every locality output must display:
1. **Rounded Central Reference Score** (nearest integer `0–100`, suppressed to **tier/band only** if scenario spread `> 15` points or `Low` proxy stability fails).
2. **Minimum–Maximum Sensitivity Range (`[min–max]`)** computed across five approved alternative methodology scenarios (`S0–S4` in `config/scoring_spec_v0_1.json`), explicitly labeled: *"Scenario sensitivity range across approved alternative weighting, decay, and spatial-proxy assumptions (not a statistical confidence interval)."*
   - `S0`: V0.1 Central Reference (`0.25 / 0.25 / 0.20 / 0.15 / 0.15`, `scale=1.0`, nearest station).
   - `S1`: Equal Domain Weights (`0.20` each across all 5 domains).
   - `S2`: Environment-Tilted (`AQI 0.30, GRN 0.20, TRN 0.20, HC 0.15, EDU 0.15`) + linear `0–500` AQI scaling.
   - `S3`: Accessibility-Tilted (`TRN 0.30, HC 0.25, EDU 0.20, AQI 0.15, GRN 0.10`) + wider decay (`1.2x d0`) + `55%` NDVI ceiling.
   - `S4`: Spatial & Station-Proxy Perturbation (second-nearest CPCB station, tighter `0.85x d0`, and `+0.5 km` distance perturbation for `Low`-confidence `Mohan Nagar` proxy).
3. **Quality Tier / Band:** `High (80–100)`, `Strong (65–79)`, `Moderate (50–64)`, `Developing (30–49)`, `Poor (0–29)`.
4. **Methodology & Coverage Metadata:** `v0.1-frozen`, `V1 survey/literature-informed weights`, `score_as_of_date`, domain coverage (`5/5 V1 domains`), and explicit locality limitations (`Mohan Nagar` proxy, `Pratap Vihar` `> 5 km` AQI gap).

### Verified `V0.1` Pilot Locality Simulation (From Live PostgreSQL Data)
| Locality | Coord. Conf. | $D_{\text{AQI}}$ | $D_{\text{TRN}}$ | $D_{\text{HC}}$ | $D_{\text{EDU}}$ | $D_{\text{GRN}}$ | Central Score | Sensitivity Range (`S0–S4`) | Tier / Band | Publication Status |
|---|---|---:|---:|---:|---:|---:|---:|---|---|---|
| **Vaishali** | `Medium` | `42.6` | `66.5` | `69.4` | `73.8` | `79.6` | **`64`** | **`[60–71]`** *(spread 11)* | `Moderate` | `SCORE_AVAILABLE_WITH_LIMITATIONS` *(shared Indirapuram AQI stn)* |
| **Vasundhara** | `High` | `38.4` | `58.7` | `57.8` | `61.3` | `81.7` | **`57`** | **`[55–63]`** *(spread 8)* | `Moderate` | `SCORE_AVAILABLE` *(with standard V1 OSM/station disclosures)* |
| **Indirapuram** | `Medium` | `42.6` | `51.2` | `67.7` | `62.1` | `67.8` | **`56`** | **`[52–63]`** *(spread 11)* | `Moderate` | `SCORE_AVAILABLE` *(with standard V1 OSM/station disclosures)* |
| **Mohan Nagar** | **`Low`** | `38.4` | `64.7` | `48.4` | `44.9` | `71.3` | **`53`** | **`[46–58]`** *(spread 12)* | `Moderate` | `SCORE_AVAILABLE_WITH_LIMITATIONS` *(`Low` proxy; `0.000 km` metro artifact)* |
| **Pratap Vihar** | `Medium` | `42.6` | `37.2` | `57.0` | `35.4` | `51.5` | **`44`** | **`[39–50]`** *(spread 11)* | `Developing` | `SCORE_AVAILABLE_WITH_LIMITATIONS` *(`5.055 km` >5 km AQI gap)* |

*(Note how Vasundhara `[55–63]`, Indirapuram `[52–63]`, and Mohan Nagar `[46–58]` overlap in scenario sensitivity — illustrating why the range and band must accompany any central score rather than presenting false-precision rankings.)*

---

## 16. Part G — Score Publication Rules

| Publication State | Trigger Condition | Output Behavior |
|---|---|---|
| **`SCORE_AVAILABLE`** | `5/5` V1 domains pass coverage & staleness; `coordinate_confidence` in `{high, medium}`; AQI nearest station `<= 5.0 km`. | Publish rounded central score, `[min–max]` sensitivity range, tier/band, coverage (`5/5`), and standard V1 domain/source disclosures. |
| **`SCORE_AVAILABLE_WITH_LIMITATIONS`** | Score passes mandatory domains (`AQI`, `GRN`) & `>= 4/5` V1 domains, **but** carries `Low` coordinate confidence (`Mohan Nagar`), `> 5 km` AQI gap (`Pratap Vihar`), stale warning (`91–180d` AQI / `12–24m` OSM), or single non-mandatory domain renormalization. | Publish score + widened sensitivity range + prominent limitation banner explaining exact caveat (and band-first emphasis if spread `> 15`). |
| **`SCORE_SUPPRESSED`** | Mandatory domain (`AQI` or `GRN`) missing/stale (`> 180d` / `> 18m`), `< 4/5` domains eligible, `unknown` locality coordinates, or Future Infrastructure lacking DPR GIS geometry (`INFRA-08`/`09`). | **Suppress numerical score** (`overall_score = NULL`); display domain evidence & explicit suppression reason. Never impute `0`. |
| **`INSUFFICIENT_EVIDENCE`** | Target domain lacks any usable locality-level dataset or methodology (`Water`, `Power`, `Circle Rates`). | Render Phase 4 `Unavailable` placeholder (`SOURCE_UNAVAILABLE` / `NOT_YET_COLLECTED`), completely excluded from V1 score denominator. |

---

## 17. Part H — Mandatory Current Quality Score Scope Label & UI Disclosure

- **Mandatory Public Display Label:**
  > **Current Neighbourhood Quality Score — V1: Air Quality, Green Environment, Education, Healthcare and Operational Transit**
- **Mandatory UI & Report Scope Statement:**
  > *"Water availability and power reliability are not included in the V1 score because validated locality-level data and methodology are not yet available."*

---

## 18. Part I — Product Positioning Decision

Earlier project ideation envisioned electricity reliability (`SAIDI`/`SAIFI` outage differentiation) as a primary competitive differentiator. Following Phase 2–4 source audits (`docs/phase-2/water-power-research.md`) confirming that neither PVVNL nor GNN/Jal Kal publishes historical locality-level outage or water-supply telemetry, continuing to market the V1 score as measuring power or water reliability would violate Principle 3.7 (Honest Scope).

**Frozen V1 Positioning Decision:**
1. **Do NOT market or describe the V1 numerical score as evaluating power reliability, water availability, or locality-level crime.**
2. **Position the V1 product around five verified strengths:**
   - **Evidence-first neighbourhood intelligence** (separating Current Quality, Future Infrastructure, and Real Estate Market Context).
   - **Transparent, reproducible methodology** (`V0.1` versioned pipeline, CPCB breakpoints, distance-decay curves, scenario sensitivity ranges).
   - **Explicit geographic and temporal limitations** (station-proxy distances, Mohan Nagar `Low`-confidence flag, seasonal AQI breakdown).
   - **Explainable locality comparisons** (side-by-side raw evidence without arbitrary hidden winners).
   - **Future infrastructure intelligence** (`INFRA-01..07` operational vs `INFRA-08..09` proposed DPR-gated pipeline).
3. **Roadmap Continuity:** Water availability and power reliability remain documented **V2 roadmap objectives** (`WaterAvailabilityCard`, `PowerReliabilityCard`, and Section 4 C6/C7 data requirements) once division/feeder telemetry or audited surveys become available.

---

## 19. Part J — `V0.1` Methodology Freeze Checklist

All eleven elements of `V0.1` are hereby frozen prior to Phase 5.3+ scoring engine implementation:
- [x] **Indicator eligibility** (`37` candidates classified across `5` statuses in `config/indicator_eligibility_v1.json`)
- [x] **Score hierarchy** (`5`-stage Current Quality + independent `4`-stage Future Infrastructure)
- [x] **Missingness & zero-imputation ban** (`8`-state taxonomy locked prior to weights)
- [x] **Coverage & renormalization rules** (`2` mandatory domains, `>= 4/5` domains, `>= 75%` per AQI season, strict renormalization limits)
- [x] **Weighting approach** (`V1 survey/literature-informed weights` via Option 2 priors: `0.25 / 0.25 / 0.20 / 0.15 / 0.15`)
- [x] **Normalization anchors** (CPCB piecewise, `[0, 60%]` NDVI, hyperbolic half-saturation distance decay)
- [x] **Confidence treatment** (`High` / `Medium` / `Low` proxy badges + spatial perturbation scenario `S4`)
- [x] **Temporal aggregation & seasonality** (`4`-season equal-weight AQI `2025-12-01`–`2026-11-30`; fixed Post-Monsoon `PB >= 4.00` NDVI)
- [x] **`score_as_of_date` & staleness rules** (`2026-12-01` baseline; domain-specific age caps & suppression triggers)
- [x] **Score publication rules** (`SCORE_AVAILABLE`, `SCORE_AVAILABLE_WITH_LIMITATIONS`, `SCORE_SUPPRESSED`, `INSUFFICIENT_EVIDENCE`)
- [x] **Range presentation & scope positioning** (rounded central integer + `S0–S4` sensitivity range + tier + mandatory Water/Power exclusion statement)

---

## 20. Task 5.4 — Future Infrastructure Evidence Assessment & Data-Sufficiency Gate

### A. Verified Project Inventory Reconciliation
Reconciled `infrastructure_projects` (`9` rows) and `project_locality_impact` (`45` rows) directly against `official_infra_register_v1` and `infra_project_impact_sample_v1` (`backend/app/scoring/future_infrastructure.py`):

| Inventory Metric | Verified Count | Notes |
|---|---:|---|
| Total rows in `infrastructure_projects` | `9` | `INFRA-01` through `INFRA-09` (`0` duplicate records) |
| **Operational projects excluded** (`INFRA-01..07`) | **`7`** | Active in Current Quality (`INFRA-01..05` Metro/RRTS) or Road Context (`INFRA-06..07`); strictly excluded from Future assessment |
| **Total unique non-operational future projects** | **`2`** | `INFRA-08`, `INFRA-09` only |
| Verified future projects (with official source & verification date) | `2` | Both verified `2026-12-06` via `https://gdaghaziabad.com` (`official_infra_register_v1`) |
| Approved projects (`approved` / `land_acquisition`) | `0` | `approval_date = NULL` for both |
| Under-construction projects (`under_construction` / `testing`) | `0` | `construction_start_date = NULL` for both |
| Proposed projects (`proposed` / `announced`) | **`2`** | `INFRA-08` (Noida Electronic City–Sahibabad via Indirapuram), `INFRA-09` (Vaishali–Mohan Nagar / Gokulpuri) |
| Unverified projects | `0` | Status verified as `proposed` (DPR pending financial sanction) |
| **Valid project GIS geometries** | **`0`** | `has_verified_geometry = false` for both |
| **Valid distance-backed locality associations** | **`0`** | All `10` rows in `project_locality_impact` (`2` projects × `5` localities) have `distance_km = NULL`, `impact_confidence = 'unknown'` (4 localities) or `'low'` (`Mohan Nagar`) |
| Eligible geometry-backed projects per locality | `0` | `0` across all `5` localities |

### B. Data-Sufficiency Gate Result (`FAIL — Numerical Score Suppressed`)
Under the provisional V1 gate (`>= 10` unique verified non-operational future projects with usable GIS geometry/location across Ghaziabad/NCR, and `>= 2` eligible project associations per locality — provisional operational minimums, not a claim of statistical validity):

- **Count Check:** `2` unique future projects (`< 10` required) -> **`FAIL`**
- **Geometry Check:** `0` valid project geometries (`< 10` required) -> **`FAIL`**
- **Locality Coverage Check:** `0` eligible distance-backed associations per locality (`< 2` required) -> **`FAIL`**
- **Gate Decision:** **`CATEGORICAL_EVIDENCE_SUMMARY_ONLY` (`numerical_score_allowed = false`).** No numeric `0–100` Future Infrastructure Score is implemented or published in V1.

### C. Implemented Categorical Evidence Summaries (Parts D & E)
Implemented via `FutureInfrastructureAssessor` ([future_infrastructure.py](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/backend/app/scoring/future_infrastructure.py)) and exposed via `GET /api/v1/scores/future` and `GET /api/v1/localities/{locality_id}/future-assessment`:
- **Truthful Locality Categories Assigned:**
  - All 5 pilot localities receive: **`Verified project associated with locality through documented corridor or geographic relationship (DPR/distance pending)`** plus secondary status **`Insufficient project evidence to assess numerically`**.
  - Neither `INFRA-08` nor `INFRA-09` is labeled as approved, under-construction, guaranteed, or within a verified distance threshold.
- **Mandatory Project Summary Fields:** Every project entry surfaces `project_name`, `project_category` (`Metro`), `project_status` (`proposed`), `project_location` (pending alignment), `associated_locality`, `distance_or_geographic_relationship` (`distance_km = NULL`), `source_url` & `source_dataset_code`, `verification_date` (`2026-12-06`), `timeline` (`Announced 2019-01-01; DPR / sanction and completion timeline pending`), `evidence_limitations`, and explicit disclaimer: *"A nearby or proposed project does not guarantee direct station connectivity, approved alignment, completion timeline, or property value benefit."*

### D. Optional Targeted Future Infrastructure Research Sprint (Part F — Pre-Implementation Protocol)
Because the V1 inventory fails the 10-project gate (`2/10`), a separate future data sprint would be required before revisiting numeric scoring. Candidate official-source streams to audit (without padding or treating unverified proposals as confirmed):
1. **RRTS & Rapid Rail Corridors (NCRTC / MoHUA):** Distinct sanctioned/DPR-stage corridors in Ghaziabad/East NCR (e.g., Delhi–Panipat, Delhi–SNB, Ghaziabad–Jewar Airport spur) — verify distinctness from `INFRA-04`/`05`, official sanction status (`proposed` vs `approved` vs `under_construction`), and gazetted station coordinates.
2. **Metro Extensions (DMRC / GDA / NMRC):** Re-verify `INFRA-08` and `INFRA-09` DPR sanction updates plus any distinct Noida/Ghaziabad Metro links (checking strictly for duplicate phases of the same extension).
3. **Major Road & Expressway Developments (NHAI / UPIDA / GDA / PWD):** Distinct non-operational expressway spurs, Northern/Eastern Peripheral interchanges, link roads, or grade-separated corridors affecting Ghaziabad wards (`INFRA-06` and `INFRA-07` are already operational and excluded).
4. **Other Major Public Transit / Civic Infrastructure:** Official multi-modal hubs (e.g., Anand Vihar / Ghaziabad railway station redevelopment, ISBT/bus-terminal modernization) with verifiable geo-coordinates and agency timelines.

**Re-Assessment Rule (Part G):** Only after a future sprint expands verified, non-duplicate, geometry-backed projects to pass the sufficiency gate—**and** a separate formal decision in `docs/decisions.md` approves Future Infrastructure weighting, decay, and aggregation rules—may numeric Future Infrastructure scoring be implemented.

---

## 21. Task 5.5 — Explainability, Sensitivity, Geographic Uncertainty & External Validation

### A. Score Explanations & Frontend Plotly Visualizations
Every locality score exposes raw measurements, normalized values, weights, weighted contributions, domain scores, sources, observation periods, geographic resolutions, limitations, missingness/coverage, and `v0.1-frozen` metadata (`GET /api/v1/localities/{id}/current-score`). Frontend Plotly visualizations are implemented in:
- [ScoreExplainabilityPanel.tsx](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/frontend/src/features/scoring/ScoreExplainabilityPanel.tsx) (integrated under the `Quality Score (V0.1)` tab of Locality Profiles): domain & indicator contribution bar charts, `S0–S4` scenario chart, and full indicator provenance audit table.
- [ScoringDiagnosticsPage.tsx](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/frontend/src/features/scoring/ScoringDiagnosticsPage.tsx) (`/scoring`): central score + `[min–max]` range plot, `14`-scenario ranking stability heatmap, and `N = 500` geographic uncertainty bar comparison. All ranges are explicitly labeled as scenario sensitivity ranges, never statistical confidence intervals.

### B–D. Weight & Normalization Sensitivity and Ranking Stability (`14` + `3` Scenarios)
Evaluated via `run_sensitivity_suite` ([sensitivity.py](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/backend/app/scoring/sensitivity.py)) across `S0–S4`, `5` One-at-a-Time (`+10%`) domain-weight perturbations, `2` intra-domain splits (`50/50`, `80/20`), `2` NDVI ceiling variations (`55%`, `65%`), and `3` approved single-domain drop/renormalization scenarios:

| Locality | `S0` Central | `S0–S4` Range | `14`-Scenario Extended Range (Spread) | Rank Range (`14` Scenarios) | Rank Frequencies (`#1..#5`) | Drop-1 Domain Renormalized (`EDU` / `HC` / `TRN`) |
|---|---:|---|---|---|---|---|
| **Vaishali** | `64` | `[60–71]` | `[60–71]` (`11`) | `#1–#1` | `14 / 0 / 0 / 0 / 0` | `62` / `63` / `63` |
| **Vasundhara** | `57` | `[55–63]` | `[55–63]` (`8`) | `#2–#3` | `0 / 13 / 1 / 0 / 0` | `57` / `57` / `57` |
| **Indirapuram** | `56` | `[52–63]` | `[52–63]` (`11`) | `#2–#3` | `0 / 1 / 13 / 0 / 0` | `55` / `54` / `58` |
| **Mohan Nagar** | `53` | `[46–58]` | `[46–58]` (`12`) | `#4–#4` | `0 / 0 / 0 / 14 / 0` | `54` / `54` / `49` |
| **Pratap Vihar** | `44` | `[39–50]` | `[39–50]` (`11`) | `#5–#5` | `0 / 0 / 0 / 0 / 14` | `46` / `41` / `47` |

- **Ranking Stability Interpretation:** While `Vaishali` (`#1`) and `Pratap Vihar` (`#5`) remain invariant across all `14` comparable scenarios, `Vasundhara` and `Indirapuram` swap `#2/#3` when Air Quality weight rises (`S2` linear AQI / `OAT +10% AQI`), and `Mohan Nagar`'s `[46–58]` range overlaps both `Indirapuram` (`[52–63]`) and `Pratap Vihar` (`[39–50]`). Consequently, **no definitive linear winner or rank table is published without sensitivity ranges.**

### E. Geographic Uncertainty Propagation (`N = 500`, `seed = 42`, PostGIS WGS84)
Reproducible uniform-area Monte Carlo perturbations (`N = 500`) recalculated all geodesic accessibility indicators and composite scores (`run_geographic_uncertainty`):

| Locality & Radius | Radius Justification | Unperturbed (`S0`) | Perturbed Min / Median / Max | IQR / Spread | Indicator Spreads (`Min–Max`) | Publication Implication |
|---|---|---:|---|---|---|---|
| **Mohan Nagar** (`r = 1.0 km`, `Low` proxy) | Covers Mohan Nagar/Rajendra Nagar zone around `node:6397652318` up to Vasundhara border (`~0.71 km` south) | `52.89` (`53`) | `48.04` / `52.63` / `55.50` | `3.04` / `7.46` | `EDU 33.7–55.5` (`21.9`), `HC_hosp 40.1–56.7` (`16.6`), `HC_clin 38.2–54.2` (`16.1`), `TRN_met 55.4–65.0` (`9.6`) | Remains Rank `#4` (`500/500`), **but** lower tail (`48.04`) crosses the `50`-pt `Moderate`/`Developing` boundary. Must publish strictly as `SCORE_AVAILABLE_WITH_LIMITATIONS` with `Low` proxy badge & `[46–58]` range. |
| **Indirapuram** (`r = 0.5 km`, `Medium`) | Covers central Indirapuram residential blocks around `way:113685210` | `56.48` (`56`) | `55.47` / `56.46` / `57.23` | `0.73` / `1.76` | `EDU 58.1–64.8` (`6.6`), `TRN_rrts 49.0–55.0` (`6.1`) | Low spatial centroid sensitivity (`1.76` pt total spread). |
| **Pratap Vihar** (`r = 0.5 km`, `Medium`) | Covers locality core around `node:4009531294` | `44.40` (`44`) | `42.63` / `44.35` / `46.01` | `1.31` / `3.39` | `TRN_met 25.9–34.2` (`8.2`), `HC_clin 40.3–48.3` (`8.1`) | Modest centroid sensitivity (`3.39` pt spread); primary limitation remains `5.055 km` AQI station gap. |

### F. Post-Hoc Internal Convergent Validity Check (Property Price Levels)
- **Strict Isolation:** Property prices never entered scoring, weights, or normalization. City-level `NHB RESIDEX` (Ghaziabad) and `RBI HPI` (Delhi) were **not** substituted for locality prices. `99acres` data remained strictly internal (`INTERNAL_ONLY` / `SOURCE_NOT_CLEARED`, zero public API/UI exposure).
- **Method & Observed Association:** Compared `V0.1` central scores (`n = 5`) against internal `99acres` `Flat/Apartment` asking prices (`Super Built up Area`, excluding partial `2026-Q4`) for `2026-Q3` (`n = 5`) and the 4-quarter complete average (`2025-Q4`–`2026-Q3`):
  - **2026-Q3 Flat Asking Price:** Spearman $\rho = 0.900$, Pearson $r = 0.939$ (same `#1` Vaishali and `#5` Pratap Vihar; `#3/#4` Indirapuram vs Mohan Nagar swapped).
  - **4-Quarter Complete Flat Mean (`2025-Q4`–`2026-Q3`):** Spearman $\rho = 0.900$, Pearson $r = 0.964$ (`#2/#3` Vasundhara vs Indirapuram swapped; `Pratap Vihar` and `Mohan Nagar` had `3/4` complete quarters due to missing `2025-Q4`).
- **Diagnostic Interpretation & Limitations:** Association is directionally consistent and strong, **but** sample size is `n = 5`, `Builder Floor` had `18` missing quarters in Mohan Nagar (`9` in Pratap Vihar), and seller asking quotes differ from registered UP transaction prices. Treated strictly as a post-hoc diagnostic check, never an optimization target.

### G. Local-Knowledge Validation Status (`5–10` Reviewers)
- **Status:** Structured non-identifying review packet and 5-question interview protocol created in [docs/phase5_local_knowledge_review_protocol.md](phase5_local_knowledge_review_protocol.md); **human field collection (`n = 5–10` Ghaziabad residents/commuters) remains pending external execution** (no fabricated reviewer responses recorded).

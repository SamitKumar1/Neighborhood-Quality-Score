# Project Decisions

Use the requested fields for each major decision. “Pending” means the decision is documented as the current proposal but has not been confirmed by both developers.

## Open decisions

- Ratify the frozen `V0.1` scoring methodology (`docs/phase5_methodology.md`, `config/scoring_spec_v0_1.json`) via Developer 1 and Developer 2 joint sign-off before Phase 5.3+ scoring implementation.
- Resolve `99acres` commercial display/redistribution licensing (`Not verified`) or replace with an authorized data source before public launch.
- Confirm frontend package manager and backend migration workflow.
- Acquire official GDA/GNN municipal ward polygons (especially to replace Mohan Nagar's `LOW`-confidence metro-station proxy).

## Records

### V1 locality scoring unit

**Decision:**
Use one locality as the V1 scoring unit; do not introduce grid cells in V1.

**Reason:**
Locality-level comparison matches the homebuyer use case and avoids implying greater precision than source data supports.

**Alternatives considered:**
Locality scoring or 500 m × 500 m grid-cell scoring.

**Limitations:**
Locality boundaries may be unavailable or differ between administrative definitions and common real-estate usage. Pilot locality lists also need reconciliation.

**Agreed by:**
Pending Developer 1 and Developer 2 review.

**Date:**
2026-11-29

### Geographic resolution and provenance on Measurements

**Decision:**
Store the source's geographic resolution on each Measurement. Retain explicit source-station and source-district foreign keys where applicable. Support instantaneous observations or period-based observations, exclusively.

**Reason:**
The locality a value is displayed for may differ from the geography where it was measured or reported. Observation periods are needed for statistics such as quarterly property prices.

**Alternatives considered:**
Store only the locality receiving the value, or preserve source geography and observation time/period separately.

**Limitations:**
This initial model does not define dedicated historical property-price or prediction entities. Data quality and missingness policies still require implementation decisions.

**Agreed by:**
Pending Developer 1 and Developer 2 review.

**Date:**
2026-11-29

### Monitoring stations and locality mapping

**Decision:**
Treat Monitoring Stations as independent geographical entities. Use Station-Locality Mapping to store the association, assignment method, and distance.

**Reason:**
One station may inform multiple localities, and each locality may have multiple candidate stations. The mapping supports transparent distance disclosure.

**Alternatives considered:**
Store one station directly on each locality or model the many-to-many relationship through a mapping entity.

**Limitations:**
Station selection methodology and mapping validity/history need to be defined. Distance alone does not establish representativeness.

**Agreed by:**
Pending Developer 1 and Developer 2 review.

**Date:**
2026-11-29

### Infrastructure project locality impacts

**Decision:**
Represent Infrastructure Projects and Localities as a many-to-many relationship through Project-Locality Impact.

**Reason:**
A single project such as the RRTS corridor can affect multiple localities, each with a different distance and impact description; each locality can be affected by multiple projects.

**Alternatives considered:**
Duplicate a project record for each locality or use a junction entity.

**Limitations:**
For linear projects, distance must refer to a meaningful station, interchange, or segment. Project status and evidence need source verification.

**Agreed by:**
Pending Developer 1 and Developer 2 review.

**Date:**
2026-11-29

### Separate current, future, and real-estate outputs

**Decision:**
Keep Current Quality Score, Future Score, and Real Estate Growth Outlook independent. Do not include property appreciation in the Current Quality Score.

**Reason:**
Present-day livability, expected infrastructure effects, and price appreciation are different concepts and require different evidence.

**Alternatives considered:**
Combine all dimensions into one score or report independent outputs.

**Limitations:**
The initial conceptual entity set does not include dedicated score-result, property-price series, or prediction entities.

**Agreed by:**
Pending Developer 1 and Developer 2 review.

**Date:**
2026-11-29

### Phase 1 scoring principles and weights

**Decision:**
Normalize indicators before combining them, account for positive and negative directionality, keep missing data distinct from zero, retain traceability to source measurements, and display coverage and confidence. Do not finalize numerical weights in Phase 1.

**Reason:**
Indicators use different units and have differing effects; transparent, reproducible scoring requires normalization, provenance, and visible uncertainty.

**Alternatives considered:**
Combine raw values or agree numerical weights before the indicator set and data coverage are validated.

**Limitations:**
Normalization methods, reference populations, weights, and publication thresholds remain open decisions.

**Agreed by:**
Pending Developer 1 and Developer 2 review.

**Date:**
2026-11-29

### Price-layer separation and temporal alignment (Real Estate Growth Outlook)

**Decision:**
Keep locality-level portal asking prices (`asking_price`, `₹/sqft`), city-level housing price indices (`NHB RESIDEX` Ghaziabad `2017-18=100`, `RBI HPI` Delhi `2010-11=100`), and government valuation schedules (`UP Circle Rates`, `₹/sq m`) as strictly separated data layers with explicit `feature_type`, `geographic_resolution`, `observation_period`, `publication_date`/`effective_date`, `unit`, and `availability_status` metadata. Never merge, average, substitute, or combine them into a generic `benchmark` feature.

**Reason:**
These layers differ in geographic resolution (locality vs. city vs. SRO/road zone), price semantics (asking quotes vs. index movements vs. stamp-duty minimums), units (`₹/sqft` vs. index vs. `₹/sq m`), and update frequencies. Enforcing `observation_period` and `publication_date`/`effective_date` prevents look-ahead leakage and stops partial quarters (e.g., `2026-Q4 Till Nov 2026`) from being treated as complete quarters.

**Alternatives considered:**
Combining portal prices, indices, and circle rates into a single unified price table.

**Limitations:**
Currently `0` OCR-verified circle-rate rows are populated (`circle_rate_series.csv` is header-only), and portal asking prices require separate bias awareness against UP Govt registered transaction averages.

**Agreed by:**
Pending Developer 1 and Developer 2 review.

**Date:**
2026-12-06

### Canonical pilot locality registry (V1)

**Decision:**
Use `backend/research/aqi/processed/validated_localities.json` as the single canonical V1 coordinate registry for the five pilot localities: **Vasundhara** (`28.6628814, 77.3757245`, High), **Vaishali** (`28.6471629, 77.3346949`, Medium), **Indirapuram** (`28.6380466, 77.3644168`, Medium), **Pratap Vihar** (`28.6444638, 77.4097432`, Medium), and **Mohan Nagar** (`28.6785372, 77.3840026`, **Low**).

**Reason:**
Tasks 2.4 (Schools/Healthcare), 2.5 (Green Cover), and 2.7 (Infrastructure/Transit) all reference `validated_localities.json`, ensuring reproducible cross-domain spatial joins until official GDA/GNN ward polygons are acquired.

**Alternatives considered:**
Using the earlier exploratory coordinates in `backend/research/aqi/docs/station_coverage.md` (which used `28.6619725, 77.3732972` for Vasundhara and secondary web centroids for Indirapuram and Mohan Nagar). Both are preserved in documentation without silently overwriting `station_coverage.md`.

**Limitations:**
No official municipal ward boundary polygons exist in V1. Mohan Nagar relies on OSM `node:6397652318` (GT Road metro station proxy under Rajendra Nagar) and must remain flagged **Low** confidence.

**Agreed by:**
Developer 1 & Developer 2 (Phase 2 Synthesis).

**Date:**
2026-12-06

---

### 99acres Data Redistribution and Public API Restriction

**Status:**
Accepted (`INTERNAL_ONLY` / Public API Restricted)

**Decision:**
Raw scraped `99acres` listing/trend observations (`167` rows in `property_price_observations` / `locality_price_extended.csv`) and any `99acres`-derived locality-level metrics remain **internal and experimental only** until commercial redistribution and public display rights are verified in writing. Aggregation does not remove licensing or redistribution risk. Public API routes (`/api/v1/localities/{id}/property-prices`, `/overview`, `/compare`, and `/sources`) must never expose raw `99acres` observations, `99acres`-derived locality asking-price metrics, or restricted listing details. Public market context may expose only `NHB RESIDEX` (`Ghaziabad`) and `RBI HPI` (`Delhi`) with their exact city-level geographic labels, and must return an explicit `NOT_PUBLISHED` / `SOURCE_NOT_CLEARED` status for locality-level asking prices.

**Reason:**
`99acres` (Info Edge) is a proprietary commercial portal whose terms for automated redistribution and public API display are `Not verified` (`docs/data-quality-and-source-evaluation.md`, `data_contracts/source_registry.csv`).

**Scope & Affected Datasets:**
- Restricted (`gated_pending_licensing`): `99acres_asking_prices_v1` (`property_price_observations`).
- Permitted as City-Level Macro Context Only: `nhb_residex_ghaziabad_v1` (`Ghaziabad`) and `rbi_hpi_delhi_v1` (`Delhi`) in `market_benchmarks` — never represented as locality-level prices, and `RBI Delhi` never labeled as Ghaziabad data.

**Public API & Internal Research Implications:**
- **Public API:** Omission of `99acres`-backed locality asking prices is enforced at the database view (`public_property_price_observations`) and centralized `publication_policy.py` service layer.
- **Internal Research:** Research/ML prototyping (`EXPERIMENTAL_PIPELINE_ONLY`) may continue internally subject to applicable source terms.

**Evidence Required to Change Decision:**
Written licensing/API redistribution clearance from Info Edge (`99acres`) or replacement with a cleared public/government dataset (e.g., OCR-verified UP SRO Circle Rates / IGRS UP).

**Review Conditions:**
Joint review by Developer 1 and Developer 2 before any Task 3.7+ public property-price exposure.

**Date:**
2026-12-09

### Final V1 indicator shortlist and exclusion decisions

**Decision:**
Lock the V1 indicator scope across the three independent outputs based on Phase 2 audit evidence (`docs/locality-data-coverage.md`, `docs/data-quality-and-source-evaluation.md`):
- **Current Quality Score (Scored Indicators):**
  1. **AQI (`Conditional`):** CPCB 5-pollutant 24H daily AQI (`PM2.5`, `PM10`, `NO2`, `SO2`, `NH3`; `94.03%` eligible) assigned via nearest core station (`2021–2026`, no IDW); `24H` `CO`/`Ozone` and `Pb` excluded.
  2. **Schools Accessibility (`Conditional`):** OSM `186` geocoded education facilities within `1 / 3 / 5 km` WGS84 geodesic buffers (kept separate from `752` non-geocoded Samagra Shiksha UP district records).
  3. **Healthcare Accessibility (`Conditional`):** OSM `274` geocoded healthcare facilities within `1 / 3 / 5 km` WGS84 geodesic buffers, keeping `hospital`, `clinic`, `doctors`, `pharmacy`, `centre`, `dentist`, and `diagnostic_laboratory` distinct.
  4. **Green Cover (`Conditional`):** Copernicus Sentinel-2 L2A `10 m` fixed-season NDVI (`> 0.20`) within `1.5 km` circular buffers (`EPSG:32643`), kept separate from OSM `leisure=park|garden` counts.
  5. **Metro & Road Accessibility (`Verified`):** Operational `INFRA-01`–`INFRA-07` straight-line WGS84 geodesic distances to OSM stations/corridors (`38` stations).
- **Macro Context Only (Not Locality-Scored):**
  - **Crime (`Conditional`):** NCRB (`2014–2022`) & UP SCRB (`2010–2016`) District (`1,111` rows) and NCRB Metro City (`2020–2022`, `144` rows) displayed strictly as Ghaziabad macro context.
- **Excluded / Deferred for V1 (`Unavailable` / `Deferred` / `Rejected`):**
  - **Water Availability** (`Unavailable` — GNN/Jal Kal billing-only, SLB city-wide, India-WRIS groundwater-only).
  - **Power Reliability** (`Unavailable` — PVVNL planned-shutdown PDFs only, UPERC DISCOM-wide).
  - **Ghaziabad SRO Circle Rates** (`Deferred` — scanned Hindi PDFs unextracted; `circle_rate_series.csv` empty).
- **Future Score (`Conditional`):** `INFRA-08` and `INFRA-09` (`Proposed` metro extensions) only, excluded from Current Quality Score and historical ML features.
- **Real Estate Growth Outlook (`Conditional` / `Experimental Pipeline Only`):** `99acres` `167` quarterly asking-price rows (`Flat/Apartment` & `Builder Floor` separate) with `NHB RESIDEX` (Ghaziabad) and `RBI HPI` (Delhi) as macro benchmarks.

**Reason:**
Only indicators with verified spatial/locality resolution and reproducible pipelines are included in V1 scoring; unavailable or district-only datasets are excluded or restricted to macro context to avoid fabricated precision.

**Alternatives considered:**
Distributing district crime totals across localities, using `24H` `CO`/`Ozone` means as 8-hour AQI inputs, or fabricating Water/Power proxies from city-wide benchmarks. All were rejected.

**Limitations:**
`Pratap Vihar` (`5.06 km` to nearest CPCB monitor) has weak AQI proximity; `Pratap Vihar` and `Mohan Nagar` have partial historical price quarters; `99acres` licensing remains `Not verified`.

**Agreed by:**
Developer 1 & Developer 2 (Phase 2 Synthesis).

**Date:**
2026-12-06

---

### 99acres Data Redistribution and Public API Restriction

**Status:**
Accepted (`INTERNAL_ONLY` / Public API Restricted)

**Decision:**
Raw scraped `99acres` listing/trend observations (`167` rows in `property_price_observations` / `locality_price_extended.csv`) and any `99acres`-derived locality-level metrics remain **internal and experimental only** until commercial redistribution and public display rights are verified in writing. Aggregation does not remove licensing or redistribution risk. Public API routes (`/api/v1/localities/{id}/property-prices`, `/overview`, `/compare`, and `/sources`) must never expose raw `99acres` observations, `99acres`-derived locality asking-price metrics, or restricted listing details. Public market context may expose only `NHB RESIDEX` (`Ghaziabad`) and `RBI HPI` (`Delhi`) with their exact city-level geographic labels, and must return an explicit `NOT_PUBLISHED` / `SOURCE_NOT_CLEARED` status for locality-level asking prices.

**Reason:**
`99acres` (Info Edge) is a proprietary commercial portal whose terms for automated redistribution and public API display are `Not verified` (`docs/data-quality-and-source-evaluation.md`, `data_contracts/source_registry.csv`).

**Scope & Affected Datasets:**
- Restricted (`gated_pending_licensing`): `99acres_asking_prices_v1` (`property_price_observations`).
- Permitted as City-Level Macro Context Only: `nhb_residex_ghaziabad_v1` (`Ghaziabad`) and `rbi_hpi_delhi_v1` (`Delhi`) in `market_benchmarks` — never represented as locality-level prices, and `RBI Delhi` never labeled as Ghaziabad data.

**Public API & Internal Research Implications:**
- **Public API:** Omission of `99acres`-backed locality asking prices is enforced at the database view (`public_property_price_observations`) and centralized `publication_policy.py` service layer.
- **Internal Research:** Research/ML prototyping (`EXPERIMENTAL_PIPELINE_ONLY`) may continue internally subject to applicable source terms.

**Evidence Required to Change Decision:**
Written licensing/API redistribution clearance from Info Edge (`99acres`) or replacement with a cleared public/government dataset (e.g., OCR-verified UP SRO Circle Rates / IGRS UP).

**Review Conditions:**
Joint review by Developer 1 and Developer 2 before any Task 3.7+ public property-price exposure.

**Date:**
2026-12-09

### Missingness policy and zero-imputation prohibition

**Decision:**
Never coerce missing, unavailable, unextracted, or `NA` values to `0`. Preserve missing observations as `null`/`NA` across all datasets and API responses:
- **AQI:** Compute daily AQI only when `>= 3` of the `5` verified 24H pollutants are non-null and at least one is `PM2.5` or `PM10`; leave remaining days (`580 / 9,722`) as `null`.
- **Schools & Healthcare:** Missing `operator:type`, `education_level`, and `beds`/`capacity` remain `null`; never infer from facility names.
- **Crime:** Missing years (`2023–2024` NCRB, `2017–2024` UP SCRB) and rotated PDF tables (`flagged_cells.csv`) remain unextracted/null.
- **Property Prices:** Do not interpolate missing quarters (`33` missing `locality × category × quarter` cells) or treat partial `2026-Q4` (`Till Nov 2026`) as a full quarter in ML targets.
- **Water & Power:** Omit from V1 composite score denominator rather than imputing `0` or city averages.

**Reason:**
Treating missing data as `0` falsely signals zero pollution, zero crime, zero facilities, or zero outages.

**Alternatives considered:**
Zero-filling or nearest-neighbor imputation across localities. Rejected due to severe distortion risk.

**Limitations:**
Composite V1 scores must dynamically re-normalize over available scored indicators or display explicit coverage badges when an indicator is missing/low-confidence.

**Agreed by:**
Developer 1 & Developer 2 (Phase 2 Synthesis).

**Date:**
2026-12-06

---

### 99acres Data Redistribution and Public API Restriction

**Status:**
Accepted (`INTERNAL_ONLY` / Public API Restricted)

**Decision:**
Raw scraped `99acres` listing/trend observations (`167` rows in `property_price_observations` / `locality_price_extended.csv`) and any `99acres`-derived locality-level metrics remain **internal and experimental only** until commercial redistribution and public display rights are verified in writing. Aggregation does not remove licensing or redistribution risk. Public API routes (`/api/v1/localities/{id}/property-prices`, `/overview`, `/compare`, and `/sources`) must never expose raw `99acres` observations, `99acres`-derived locality asking-price metrics, or restricted listing details. Public market context may expose only `NHB RESIDEX` (`Ghaziabad`) and `RBI HPI` (`Delhi`) with their exact city-level geographic labels, and must return an explicit `NOT_PUBLISHED` / `SOURCE_NOT_CLEARED` status for locality-level asking prices.

**Reason:**
`99acres` (Info Edge) is a proprietary commercial portal whose terms for automated redistribution and public API display are `Not verified` (`docs/data-quality-and-source-evaluation.md`, `data_contracts/source_registry.csv`).

**Scope & Affected Datasets:**
- Restricted (`gated_pending_licensing`): `99acres_asking_prices_v1` (`property_price_observations`).
- Permitted as City-Level Macro Context Only: `nhb_residex_ghaziabad_v1` (`Ghaziabad`) and `rbi_hpi_delhi_v1` (`Delhi`) in `market_benchmarks` — never represented as locality-level prices, and `RBI Delhi` never labeled as Ghaziabad data.

**Public API & Internal Research Implications:**
- **Public API:** Omission of `99acres`-backed locality asking prices is enforced at the database view (`public_property_price_observations`) and centralized `publication_policy.py` service layer.
- **Internal Research:** Research/ML prototyping (`EXPERIMENTAL_PIPELINE_ONLY`) may continue internally subject to applicable source terms.

**Evidence Required to Change Decision:**
Written licensing/API redistribution clearance from Info Edge (`99acres`) or replacement with a cleared public/government dataset (e.g., OCR-verified UP SRO Circle Rates / IGRS UP).

**Review Conditions:**
Joint review by Developer 1 and Developer 2 before any Task 3.7+ public property-price exposure.

**Date:**
2026-12-09

### Mandatory UI and API disclosure rules

**Decision:**
Every V1 API payload and UI card/tooltip must surface explicit provenance and limitation disclosures:
1. **Proximity ≠ Travel Time or Quality:** Label Schools, Healthcare, Parks, and Metro metrics as *"Straight-line geodesic proximity from locality reference point"*; never claim road travel time, capacity, or service quality.
2. **Mohan Nagar Proxy Warning:** Display a visible **Low Geographic Confidence** badge on all Mohan Nagar spatial metrics (`node:6397652318` metro-station proxy).
3. **AQI Scope Disclosure:** State that V1 AQI uses the `5` verified 24H pollutants (`PM2.5`, `PM10`, `NO2`, `SO2`, `NH3`), excludes `CO`, `O3`, and `Pb`, and reflects station-level measurements (`Pratap Vihar` `>5 km` caveat).
4. **Crime Context Disclosure:** Display Crime strictly under a Ghaziabad District / Metro City banner, explicitly stating no locality-level crime attribution exists.
5. **Price Disclosure:** Label `99acres` figures as **seller asking prices** (`Super Built up Area`), distinct from registered transactions and circle rates, and flag `2026-Q4` as partial (`Till Nov 2026`).
6. **Mandatory Attribution:** Include `© OpenStreetMap contributors` (`https://www.openstreetmap.org/copyright`, ODbL) wherever OSM-derived Schools, Healthcare, Parks, or Transit data is displayed, plus Copernicus/ESA CC-BY-4.0 attribution for Green Cover.

**Reason:**
Transparent disclosure prevents homebuyers from misinterpreting spatial proxies, asking quotes, or district aggregates as guaranteed street-level measurements.

**Alternatives considered:**
Hiding methodology caveats in backend documentation only. Rejected to preserve user trust and ODbL compliance.

**Limitations:**
`99acres` redistribution/display terms remain `Not verified` and must be cleared before public deployment.

**Agreed by:**
Developer 1 & Developer 2 (Phase 2 Synthesis).

**Date:**
2026-12-06

---

### 99acres Data Redistribution and Public API Restriction

**Status:**
Accepted (`INTERNAL_ONLY` / Public API Restricted)

**Decision:**
Raw scraped `99acres` listing/trend observations (`167` rows in `property_price_observations` / `locality_price_extended.csv`) and any `99acres`-derived locality-level metrics remain **internal and experimental only** until commercial redistribution and public display rights are verified in writing. Aggregation does not remove licensing or redistribution risk. Public API routes (`/api/v1/localities/{id}/property-prices`, `/overview`, `/compare`, and `/sources`) must never expose raw `99acres` observations, `99acres`-derived locality asking-price metrics, or restricted listing details. Public market context may expose only `NHB RESIDEX` (`Ghaziabad`) and `RBI HPI` (`Delhi`) with their exact city-level geographic labels, and must return an explicit `NOT_PUBLISHED` / `SOURCE_NOT_CLEARED` status for locality-level asking prices.

**Reason:**
`99acres` (Info Edge) is a proprietary commercial portal whose terms for automated redistribution and public API display are `Not verified` (`docs/data-quality-and-source-evaluation.md`, `data_contracts/source_registry.csv`).

**Scope & Affected Datasets:**
- Restricted (`gated_pending_licensing`): `99acres_asking_prices_v1` (`property_price_observations`).
- Permitted as City-Level Macro Context Only: `nhb_residex_ghaziabad_v1` (`Ghaziabad`) and `rbi_hpi_delhi_v1` (`Delhi`) in `market_benchmarks` — never represented as locality-level prices, and `RBI Delhi` never labeled as Ghaziabad data.

**Public API & Internal Research Implications:**
- **Public API:** Omission of `99acres`-backed locality asking prices is enforced at the database view (`public_property_price_observations`) and centralized `publication_policy.py` service layer.
- **Internal Research:** Research/ML prototyping (`EXPERIMENTAL_PIPELINE_ONLY`) may continue internally subject to applicable source terms.

**Evidence Required to Change Decision:**
Written licensing/API redistribution clearance from Info Edge (`99acres`) or replacement with a cleared public/government dataset (e.g., OCR-verified UP SRO Circle Rates / IGRS UP).

**Review Conditions:**
Joint review by Developer 1 and Developer 2 before any Task 3.7+ public property-price exposure.

**Date:**
2026-12-09

---

### Phase 5.1 — Indicator Eligibility, Normalization Anchors, and Temporal Rules

**Status:**
Proposed for Phase 5.2 Sign-Off (`docs/phase5_methodology.md`, `config/indicator_eligibility_v1.json`)

**Decision:**
Lock the V1 Task 5.1 indicator eligibility and anchor design prior to any scoring implementation:
1. **Two Independent Assessments & Price Exclusion:** *Current Neighbourhood Quality* and *Future Infrastructure Potential* remain strictly separate. Property prices (`99acres`), indices (`NHB RESIDEX`, `RBI HPI`), and circle rates are banned from scoring inputs.
2. **Current Quality Scored Indicator Set (`7` scored indicators across `5` domains):**
   - **Air Quality:** `IND-AQI-01` (CPCB 5-pollutant 24H proxy: `PM2.5`, `PM10`, `NO2`, `SO2`, `NH3`; `CO`/`O3` 24H & `Pb` excluded; official CPCB `0–500` breakpoint scale piecewise-inverted; equal-weight 4-season aggregation over `2025-12-01`–`2026-11-30` with `>= 75%` seasonal coverage requirement and mandatory seasonal profile disclosure).
   - **Education Accessibility:** `IND-EDU-01` (`school` only, exponential distance-decay $d_0 = 1.5\text{ km}$, $R_{\max} = 5.0\text{ km}$, hyperbolic half-saturation $A_{50} = 5.0$; `college`/`university` contextual; `kindergarten` and `1/3/5 km` band counts excluded).
   - **Healthcare Accessibility:** `IND-HC-01` (`hospital`, $d_0 = 2.5\text{ km}$, $R_{\max} = 5.0\text{ km}$, $A_{50} = 10.0$) and `IND-HC-02` (`clinic`, $d_0 = 1.5\text{ km}$, $R_{\max} = 5.0\text{ km}$, $A_{50} = 3.0$) kept strictly separate; `pharmacy` and `1/3/5 km` band counts excluded; `doctors`/`centre`/`dentist`/`diagnostic_laboratory` contextual.
   - **Green Environment:** `IND-GRN-01` (Sentinel-2 L2A `veg_pct_gt_0_20` in `1.5 km` buffer under fixed post-monsoon `PB >= 4.00` window `2026-11-29`, linear `[0%, 60%]` absolute anchor). `mean_ndvi` and `dense_veg_pct_gt_0_30` ($r \ge 0.993$) and OSM `green_spaces` (`area_sqm` `0/565` in DB, pocket-park fragmentation bias) remain `Contextual only`.
   - **Operational Transit:** `IND-TRN-01` (Operational Metro `INFRA-01..03`, $d_0 = 1.5\text{ km}$, $R_{\max} = 10.0\text{ km}$, $A_{50} = 1.5$) and `IND-TRN-02` (Operational RRTS `INFRA-04..05`, $d_0 = 2.5\text{ km}$, $R_{\max} = 10.0\text{ km}$, $A_{50} = 0.5$); road corridors (`IND-TRN-03`) remain `Contextual only` (also noting `transit.py` `motorway`/`trunk` semantic swap).
3. **Excluded / Unavailable & Suppressed Scores:** `Water Availability` (`IND-WAT-01`) and `Power Reliability` (`IND-PWR-01`) remain `Planned but unavailable` (`UNAVAILABLE`, Phase 4 placeholders preserved). `Future Infrastructure Potential` (`INFRA-08`, `INFRA-09`) has its V1 numerical score **suppressed** (`SUPPRESSED_INSUFFICIENT_GEOMETRY`) until DPR alignment and verified corridor coordinates are sanctioned.
4. **Common `score_as_of_date` & Missingness:** Baseline `score_as_of_date` set to `2026-12-01` with explicit staleness windows and the 8-state missingness taxonomy (`NO_OBSERVATIONS`, `SOURCE_UNAVAILABLE`, `INSUFFICIENT_COVERAGE`, `UNCERTAIN_GEOGRAPHIC_REFERENCE`, `NOT_YET_COLLECTED`, `NOT_APPLICABLE`, `RESTRICTED_PUBLICATION`, `INVALID_OBSERVATION`).

**Reason:**
Prevents 5-locality min-max distortion, seasonal AQI masking, overlapping distance-band double-counting, unverified OSM/district cross-source merging, and fabricated scores for unmeasured domains.

**Alternatives considered:**
Min-max normalizing AQI/NDVI/facilities across the 5 pilot localities, weighting `1/3/5 km` counts jointly, using unqualified annual AQI means, or scoring `INFRA-08`/`09` without corridor geometry. All rejected.

**Limitations:**
Official ward polygons remain absent (`Mohan Nagar` `Low` proxy); OSM school/hospital completeness cannot be fully validated against non-geocoded Samagra Shiksha UP (`0` verified matches) or Ayushman Bharat PDF (`~11/21` spot-checked pilot hospitals absent/unmatched); `Pratap Vihar` AQI station gap (`5.055 km`) requires sensitivity disclosure.

**Agreed by:**
Pending Developer 1 and Developer 2 review (Task 5.1 Gate).

**Date:**
2026-12-10

---

### Phase 5.2 — V0.1 Methodology Freeze (Missingness-First, Weighting, Sensitivity Range, and Publication)

**Status:**
`V0.1` Frozen Specification (Pending Final Developer 1 & Developer 2 Ratification in Workshop Sign-Off; `docs/phase5_methodology.md`, `config/scoring_spec_v0_1.json`)

**Decision:**
Freeze the `V0.1` Current Neighbourhood Quality and Future Infrastructure Potential methodology across all 11 governance dimensions:
1. **Missingness & Coverage Fixed Before Weights:** Mandatory domains are `Air Quality` (`IND-AQI-01`) and `Green Environment` (`IND-GRN-01`); overall scoring requires both mandatory domains plus `>= 4 of 5` V1 domains (`>= 80%`) and `>= 5 of 7` eligible indicators (`>= 71%`). `Water` and `Power` carry `0` weight in the V1 denominator (never renormalized per locality). Proportional weight renormalization is forbidden if a mandatory domain fails and permitted only when at most `1` non-mandatory domain (`Education`, `Healthcare`, or `Operational Transit`) is missing, with mandatory `SCORE_AVAILABLE_WITH_LIMITATIONS` disclosure explaining the shifted effective weights.
2. **Weighting Basis & Mandatory Label:** Adopt Option 2 (**Literature-Informed Priors**: MoHUA *Ease of Living Index*, MoHUA *URDPFI Guidelines* / NCRPB, WHO *AQG 2021* & *Urban Green Spaces Brief*, TOD / Hansen gravity decay; `docs/phase5_literature_and_survey_notes.md`) rather than fabricating uncollected survey data. Frozen domain weights: `Air Quality` (`0.25`), `Operational Transit` (`0.25`: Metro `0.65`, RRTS `0.35`), `Healthcare` (`0.20`: Hospital `0.65`, Clinic `0.35`), `Education` (`0.15`), `Green Environment` (`0.15`). Official label: **`V1 survey/literature-informed weights`** (never *expert validated*, *statistically representative*, *scientifically proven*, or *universally applicable*).
3. **Score & Range Presentation:** Publish a rounded integer central score (suppressed to tier/band only if spread `> 15`) paired with the `[min–max]` range from the five approved methodology scenarios (`S0–S4`), explicitly labeled as a *scenario sensitivity range across approved alternative assumptions (not a statistical confidence interval)*, plus tier (`High 80–100`, `Strong 65–79`, `Moderate 50–64`, `Developing 30–49`, `Poor 0–29`), methodology version (`v0.1-frozen`), coverage badge, and locality limitations.
4. **Publication States & Future Suppression:** Enforce `SCORE_AVAILABLE`, `SCORE_AVAILABLE_WITH_LIMITATIONS`, `SCORE_SUPPRESSED`, and `INSUFFICIENT_EVIDENCE`. Suppress numerical Future Infrastructure scoring (`INFRA-08`, `INFRA-09`) until DPR alignment geometry is approved.
5. **Mandatory Scope Display Label:** `"Current Neighbourhood Quality Score — V1: Air Quality, Green Environment, Education, Healthcare and Operational Transit"` paired with `"Water availability and power reliability are not included in the V1 score because validated locality-level data and methodology are not yet available."`

**Reason:**
Enforces missingness-first discipline, avoids false precision across overlapping sensitivity ranges (`Vasundhara [55–63]`, `Indirapuram [52–63]`, `Mohan Nagar [46–58]`), and prevents two developers from misrepresenting internal alignment as independent expert validation.

**Alternatives considered:**
Running a 2-developer pseudo-AHP, fabricating 20–30 homebuyer survey responses, displaying unbanded decimal scores, or allowing renormalization across missing Air Quality / Green Cover. All rejected.

**Limitations:**
Option 2 weights reflect literature priors rather than an empirical Ghaziabad homebuyer sample (optional `n = 20–30` exploratory survey protocol documented for V1.1); Mohan Nagar (`Low` proxy) and Pratap Vihar (`5.055 km` AQI station gap) remain `SCORE_AVAILABLE_WITH_LIMITATIONS`.

**Agreed by:**
Pending Developer 1 and Developer 2 joint ratification (`V0.1` Workshop Freeze).

**Date:**
2026-12-10

---

### Phase 5.2 — V1 Product Positioning Decision (Evidence-First vs. Power-Reliability Claim)

**Status:**
`V0.1` Frozen Positioning Policy

**Decision:**
Retire the original competitive-differentiation claim that V1 scores evaluate **power reliability** (or water availability), and formally position the V1 product around:
1. **Evidence-first neighbourhood intelligence** (separating Current Quality, Future Infrastructure, and Real Estate Market Context).
2. **Transparent, reproducible methodology** (`v0.1-frozen`, CPCB breakpoints, distance-decay functions, scenario sensitivity ranges).
3. **Explicit geographic and temporal limitations** (station-proxy distances, seasonal AQI profiles, Mohan Nagar `Low`-confidence disclosure).
4. **Explainable locality comparisons** (raw evidence + sensitivity bands without hidden composite winners).
5. **Future infrastructure intelligence** (`INFRA-01..07` operational vs `INFRA-08..09` proposed DPR-gated pipeline).

Power reliability and water availability remain documented **V2 roadmap objectives** with explicit telemetry unlock requirements (`docs/phase5_methodology.md` Section 4 C6/C7) and visible Phase 4 `Unavailable` placeholders.

**Reason:**
Honest scope (Principle 3.7): neither PVVNL nor GNN/Jal Kal publishes historical locality-level outage or tap-supply reliability telemetry.

**Alternatives considered:**
Marketing planned-shutdown PDFs or city-wide benchmarks as locality power/water scores. Rejected as misleading and unscientific.

**Limitations:**
Homebuyers seeking verified outage/supply metrics cannot yet obtain them in V1 and must see explicit `Unavailable` status until V2 utility datasets are acquired.

**Agreed by:**
Pending Developer 1 and Developer 2 joint ratification (`V0.1` Workshop Freeze).

**Date:**
2026-12-10

---

### Phase 5.4 — Future Infrastructure Data-Sufficiency Gate (`FAIL` -> Categorical Summary Only)

**Status:**
Active V1 Policy (`backend/app/scoring/future_infrastructure.py`, `docs/phase5_methodology.md` Section 20)

**Decision:**
Enforce the Task 5.4 data-sufficiency gate and suppress numerical `0–100` Future Infrastructure scoring for V1:
1. **Verified Inventory Counts:** Out of `9` records in `infrastructure_projects`, `7` (`INFRA-01..07`) are `operational` and excluded from Future assessment; only `2` unique non-operational future projects exist (`INFRA-08`, `INFRA-09`), both `proposed` with `0` approved/under-construction records, `0` verified GIS geometries, and `0` non-null `distance_km` locality associations (`10` `project_locality_impact` rows all have `distance_km = NULL`).
2. **Gate Outcome (`FAIL`):** Fails the provisional minimum gate (`>= 10` unique verified non-operational projects with usable GIS geometry and `>= 2` eligible associations per locality).
3. **Categorical Evidence Summary Only:** Publish truthful categorical locality summaries (`GET /api/v1/scores/future`, `GET /api/v1/localities/{id}/future-assessment`) with full project provenance, DPR-pending timeline disclosures, and explicit non-guarantee disclaimers. No numeric Future Infrastructure scoring engine may be implemented unless a future official-source research sprint passes the gate and a separate methodology decision authorizes numeric scoring.

**Reason:**
Generating a `0–100` numeric Future Score from `2` proposed projects with `NULL` coordinates would fabricate precision and violate Principles 3.4 and 3.6.

**Alternatives considered:**
Counting operational projects (`INFRA-01..07`) in the future score or fabricating synthetic distances for `INFRA-08`/`09`. Both rejected.

**Limitations:**
Homebuyers see qualitative proposed corridor context without a numerical Future Infrastructure score until DPR alignments and a broader verified Ghaziabad project register are available.

**Agreed by:**
Pending Developer 1 and Developer 2 joint ratification (Task 5.4 Gate).

**Date:**
2026-12-10

---

### Phase 5.6 — Database Persistence, Versioned Scoring APIs, and Frontend Integration

**Status:**
Implemented & Verified (`v0.1-frozen`, Alembic `b1bee717a8fe`)

**Decision:**
Extend `score_snapshots` (via Alembic migration `b1bee717a8fe`) with explicit `sensitivity_min`, `sensitivity_max`, `score_tier`, `publication_state`, `calculated_at`, `input_references`, `domain_contributions`, `sensitivity_scenarios`, `coverage_details`, `limitations`, `methodology_metadata`, and `categorical_assessment` columns; expose all Task 5.6 FastAPI endpoints (`/api/v1/scores/current-quality/{id}`, `/breakdown`, `/history`, `/api/v1/scores/future-infrastructure/{id}`, `/api/v1/scoring/methodology`, `/api/v1/scoring/coverage/{id}`); and surface backend-computed scores, scenario ranges, Plotly explainability charts, and categorical Future Infrastructure summaries in the React frontend without client-side calculation.

**Reason:**
Preserves immutable historical snapshots per `(locality_id, score_domain, methodology_version, scoring_date)` and avoids creating unnecessary project-scoring tables while the Future Infrastructure numeric gate remains failed.

**Alternatives considered:**
Computing scores client-side in TypeScript or creating separate future-project numeric score tables. Both rejected.

**Limitations:**
Final `V0.1` sign-off and `5–10` resident local-knowledge field interviews remain pending human review/collection.

**Agreed by:**
Pending Developer 1 and Developer 2 final Phase 5 sign-off.

**Date:**
2026-12-10

---

## Phase 6 — Task 6.1: Data Readiness, Licensing & Publication Track Decision

### Gate 1 Decision: Track A (Public Product) + Track B (Internal Research) Separation

**Status:**
Decided (`Gate 1` satisfied; Pending Developer 1 & Developer 2 Joint Sign-Off)

**Decision:**
The project adopts **Track A — Public Product Track** for all public-facing APIs and frontend views, paired with **Track B — Internal Research Track** for restricted `99acres` analysis:
1. **Public Product (Track A):** Public pages and APIs may expose **only** licensed or publicly eligible city-level market benchmarks (`nhb_residex_ghaziabad_v1` and `rbi_hpi_delhi_v1`) with explicit city-level geographic labels (`Ghaziabad` and `Delhi`, never locality-level) and attribution. `PublicationPolicy` (`publication_eligibility IN ('public', 'public_with_attribution')`) and `public_property_price_observations` continue to block `99acres_asking_prices_v1` (`gated_pending_licensing`) from public APIs and UI.
2. **Internal Research (Track B):** `99acres_asking_prices_v1`-based historical asking-price analysis, the Phase 6 historical infrastructure backtest, and any experimental growth-outlook baselines or models remain strictly inside internal research scripts/notebooks/reports (`backend/research/`). No restricted observations, derived locality aggregates, or model predictions may be published via public APIs or UI unless written commercial/licensing clearance is obtained.
3. **Price-Layer & Phase 5 Independence:** Asking prices (`99acres`), transaction benchmarks (`RBI HPI`, `UP Govt 1Y` snapshot), and valuation/market HPI (`NHB RESIDEX`) remain strictly separated. Phase 5 Current Neighbourhood Quality Scores, domain scores, weights, and Future Infrastructure assessments must never be used as Phase 6 model inputs, and Phase 6 outputs must never modify Phase 5 scores or weights.
4. **Initial ML Feasibility:** With `5` localities, `19` complete quarters (`2022-Q1`–`2026-Q3`, excluding `9` partial `2026-Q4` rows), `Flat/Apartment` yields `65` overlapping `4Q` forward pairs (`~16.2` effective independent observations) and `Builder Floor` yields `48` (`~12.0` effective independent observations, with `Mohan Nagar` at `2/20`). Complex ML (XGBoost) deferral is expected unless pre-committed Task 6.3 thresholds are satisfied.

**Reference:**
- [Phase 6 Data Readiness Audit](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/docs/phase6_data_readiness.md)
- [Phase 6 Data Readiness Config](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/config/phase6_data_readiness_v1.json)

**Agreed by:**
Pending Developer 1 and Developer 2 Joint Sign-Off.

**Date:**
2026-12-10

---

## Phase 6 — Task 6.2: Historical Real Estate Market Dataset & Appreciation Analysis (Gate 2)

**Status:**
Verified (`Gate 2` satisfied; Internal Research Track B only; Pending Developer 1 & Developer 2 Joint Sign-Off)

**Decision:**
1. **Complete-Quarter Primary Window (`2022-Q1`–`2026-Q3`):** Primary locality appreciation and CAGR calculations use only the `19` complete quarters (`2022-Q1`–`2026-Q3`). The `9` partial-quarter observations in `2026-Q4` (`"Till Nov 2026"`) are preserved with `is_partial_period = True` and excluded from primary CAGR calculations because including them depresses `Builder Floor` CAGRs by `3.26`–`3.78` percentage points (`Vaishali` `14.44%` → `10.75%`, `Vasundhara` `15.96%` → `12.18%`).
2. **No Fabrication of Listing Counts:** `99acres` historical tooltips do not expose `listing_count` (`sample_count`). This field is preserved as unavailable (`NULL`), and low-listing-count sensitivity analysis is explicitly recorded as not executable.
3. **Unsupported Trends Labelled Unavailable:** `Mohan Nagar — Builder Floor` (`2/19` complete quarters) is explicitly labelled `UNAVAILABLE` for YoY, multi-year appreciation, and CAGR.
4. **Track B Containment:** All Task 6.2 datasets, scripts, reports, and SVG charts remain strictly under `backend/research/real_estate_prices/` with zero public API or frontend exposure.

**Reference:**
- [Task 6.2 Market Analysis Script](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/backend/research/real_estate_prices/scripts/task6_2_market_analysis.py)
- [Task 6.2 Historical Market Report](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/backend/research/real_estate_prices/docs/task6_2_historical_market_report.md)
- [Task 6.2 Missingness & Quality Report](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/backend/research/real_estate_prices/docs/task6_2_missingness_quality_report.md)

**Agreed by:**
Pending Developer 1 and Developer 2 Joint Sign-Off.

**Date:**
2026-12-10

---

## Phase 6 — Task 6.3: Pre-Registered Infrastructure Exposure Backtest Outcome (Gate 3)

**Status:**
Executed (`2026-12-10`); Negative / Inconclusive Causal Evidence; Pending Gate 3 Joint Developer Review

**Decision:**
1. **Pre-Registered Plan Followed Without Deviation:** Tested `INFRA-04` (`2023-Q4` operational) using pre-specified Exposed (`<= 2.0 km`: `Vasundhara`, `Mohan Nagar`) vs Comparison (`> 3.0 km`: `Pratap Vihar`, `Indirapuram`, `Vaishali`) groups and `ExcessQoQ` vs `NHB RESIDEX Ghaziabad HPI@Assessment`.
2. **Failed Pre-Trend & Placebo Diagnostics:** Pre-trends diverged (`[-6Q, -2Q]` balanced mean `+4.162 pp` vs `+1.444 pp`) and a pre-event placebo cutoff (`2022-Q4`) produced a spurious `+7.464 pp` balanced DID. Post-`2023-Q4` DID estimates were negative (`-2.538 pp` to `-7.187 pp`).
3. **No Causal Claim Permitted:** The backtest does **not** support a causal claim that infrastructure proximity/operation increased excess appreciation. `Pratap Vihar` remains explicitly labelled exploratory/anecdotal.

**Reference:**
- [Phase 6 Infrastructure Backtest](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/docs/phase6_infrastructure_backtest.md)
- [Task 6.3 Backtest Script](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/backend/research/real_estate_prices/scripts/task6_3_infra_backtest.py)

**Agreed by:**
Pending Developer 1 and Developer 2 Joint Sign-Off.

**Date:**
2026-12-10

---

## Phase 6 — Task 6.4: Quantitative ML Eligibility Thresholds & Gate 4 Deferral

**Status:**
Decided (`2026-12-10`) — **Gate 4 Failed; Supervised ML Model Fitting Deferred**

**Pre-Committed Thresholds (`2026-12-10`):**
- Usable locality-quarter observations before target construction: `>= 200` (Observed: `89` `Flat/Apartment`, `69` `Builder Floor`, `158` combined — **FAIL**)
- Distinct eligible localities: `>= 10` (Observed: `5` — **FAIL**)
- Distinct consecutive complete quarters: `>= 20` (Observed: `19` complete `2022-Q1`–`2026-Q3` — **FAIL**)
- Maximum missing share in eligible panel: `<= 20%` (Observed: `6.32%` `Flat/Apartment` PASS; `27.37%` `Builder Floor` **FAIL**)
- Non-overlapping `4Q` excess target windows (`NHB HPI@Assessment`-aligned): `>= 50` (Observed: `15` `Flat/Apartment`, `11` `Builder Floor` — **FAIL**)
- Minimum non-overlapping target windows per locality: `>= 3` (Observed: `3` `Flat/Apartment` PASS; `0` `Mohan Nagar Builder Floor` **FAIL**)
- Localities represented in non-overlapping target set: `>= 10` (Observed: `5` `Flat/Apartment`, `4` `Builder Floor` — **FAIL**)

**Decision:**
Under the automatic deferral rule, **supervised ML model fitting (Ridge & XGBoost) is deferred** and must not be overridden after examining results. Any future reconsideration requires a new dated decision and expanded, rights-cleared data satisfying all thresholds.

**Reference:**
- [Phase 6 ML Dataset Specification](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/docs/phase6_ml_dataset_specification.md)
- [Task 6.4 Feasibility Script](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/backend/research/real_estate_prices/scripts/task6_4_ml_feasibility_and_features.py)

**Agreed by:**
Pending Developer 1 and Developer 2 Joint Sign-Off.

**Date:**
2026-12-10

---

## Phase 6 — Task 6.5: Baseline Evaluation, ML Deferral & Publication Classification (Gate 5)

**Status:**
Verified (`Gate 5` satisfied via documented ML deferral; Pending Developer 1 & Developer 2 Joint Sign-Off)

**Decision:**
1. **Ridge & XGBoost Deferred / Ineligible:** Because Gate 4 failed (`Flat/Apartment` `5/7` failed, `Builder Floor` `7/7` failed), Ridge regression and optional XGBoost model fitting are formally deferred (`XGBoost` not attempted; no `SHAP` generated).
2. **Baseline Evaluation Complete:** Evaluated the `3` simple baselines on `15` non-overlapping `4Q` excess windows (`Flat/Apartment`). Naive persistence performed worse than the zero-excess benchmark (`MAE = 17.937` vs `13.816 pp`), and LOLO historical mean worsened MAE in `3` of `5` localities (`Mohan Nagar`, `Pratap Vihar`, `Vaishali`).
3. **Publication Classification & No Numerical Outlook:** Publication classification is **`Experimental / Research Appendix`**. Because `N = 5`–`15` non-overlapping windows are too small for defensible uncertainty intervals, **no numerical outlook is published** (Outcomes 4 & 5).

**Reference:**
- [Task 6.5 Baseline Evaluation Report](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/backend/research/real_estate_prices/docs/task6_5_baseline_evaluation_report.md)
- [Task 6.5 Baseline Script](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/backend/research/real_estate_prices/scripts/task6_5_baseline_evaluation.py)

**Agreed by:**
Pending Developer 1 and Developer 2 Joint Sign-Off.

**Date:**
2026-12-10

---

## Phase 6 — Task 6.6: Platform Integration & Phase Completion (Gate 6)

**Status:**
Completed (`2026-12-10`); Pending Developer 1 & Developer 2 Joint Sign-Off

**Decision:**
1. **Track A Public API & Frontend Integration:** Added Track A-compliant endpoints (`/api/v1/real-estate/market-benchmarks`, `/api/v1/real-estate/methodology`, `/api/v1/real-estate/{locality_id}/infrastructure-milestones`) and updated `RealEstateDashboard.tsx` to display city-level benchmarks, the negative/inconclusive internal infrastructure backtest summary, and the Gate 4 ML deferral status with zero `99acres` exposure and no prediction endpoints.
2. **Phase 5 Independence Preserved:** Zero Phase 6 outputs or real-estate data enter Phase 5 scoring.

**Reference:**
- [Phase 6 Test Report](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/docs/phase6_test_report.md)
- [Phase 6 Completion Report](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/docs/phase6_completion_report.md)

**Agreed by:**
Pending Developer 1 and Developer 2 Joint Sign-Off.

**Date:**
2026-12-10

---

## Phase 6 — Task 6.3: Pre-Registered Historical Infrastructure Exposure Backtest Plan

**Status:**
Pre-Registered (`2026-12-10`) Prior to Backtest Execution; Pending Gate 3 Joint Review

**Pre-Registered Specification:**
1. **Primary Hypothesis:** Localities within `<= 2.0 km` of `INFRA-04` (Namo Bharat RRTS Priority Section, operational `2023-10-20` / `2023-Q4`) experienced different subsequent excess quarterly asking-price appreciation (vs `NHB RESIDEX Ghaziabad HPI@Assessment`) than less-exposed pilot localities (`> 3.0 km`).
2. **Fixed Comparison Assignment:** Exposed (`Vasundhara` `0.910 km`, `Mohan Nagar` `1.966 km`) vs Less-Exposed (`Pratap Vihar` `3.138 km`, `Indirapuram` `3.300 km`, `Vaishali` `3.979 km`), with balanced complete-case sensitivity (`Vasundhara` vs `Indirapuram` + `Vaishali`).
3. **Mandatory Checks:** Pre-trend difference (`2022-Q2`–`2023-Q2`), placebo operational milestone (`2022-Q4`), anticipation window (`[-2Q, -1Q]`), and explicit `EXPLORATORY` framing due to $N=5$ localities.

**Reference:**
- [Phase 6 Infrastructure Backtest](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/docs/phase6_infrastructure_backtest.md)

**Agreed by:**
Pending Developer 1 and Developer 2 Joint Sign-Off.

**Date:**
2026-12-10

---

## Phase 7 — Task 7.4: Pre-Committed Numerical Release Criteria

**Status:**
Frozen Prior to Task 7.4 Testing (`2026-12-11`)

**Pre-Committed Acceptance Criteria:**
1. **Locality API latency:** `p95` below `750 ms` on a warm instance.
2. **Comparison API latency:** `p95` below `750 ms` on a warm instance.
3. **Cold-start behaviour:** First-request latency measured and documented separately; UI displays loading/retry state and does not misreport cold-start as warm performance.
4. **First meaningful mobile load:** Below `4 seconds` on a documented mid-range phone and typical mobile connection.
5. **Automated accessibility:** Zero critical automated accessibility violations.
6. **Lighthouse accessibility:** Score of at least `90` on tested critical pages.
7. **Backup restoration:** Complete within `30 minutes`, with required record-count checks passing.
8. **Pilot comprehension:** At least `80%` of participants answer each pre-registered comprehension question correctly.

**Date:**
2026-12-11

---

## Phase 8 — Task 8.6: Second Usability Pilot Protocol & Release Governance

**Status:**
Protocol Frozen (`2026-12-11`); External Human Sessions Pending (Gate 6)

**Comprehension Question Set (Phase 7 `Q1–Q10` Unchanged + 2 Phase 8 Questions, `>= 80%` Per-Question Bar):**
- `Q1–Q10`: Retained verbatim from Phase 7 Task 7.6.
- `Q11`: *Why might a comparison show only the common indicator set?* -> **To ensure fair comparison across indicators available for all selected localities without concealing unequal coverage.**
- `Q12`: *Does a passing facility audit prove that the underlying source is complete?* -> **No. A passing sample does not prove complete OpenStreetMap or source coverage.**

**Governance & Release Classification Decision:**
- **Current Classification:** `Internal Demonstration` (target `Limited Controlled Pilot` once `8–12` external sessions pass).
- **Public Beta Status:** **Not Approved** (Terms & Disclaimer have not undergone qualified legal review, and external usability pilot sessions are pending).

**Date:**
2026-12-11

---

## Phase 9 — Task 9.1: Final Scope Freeze & Freeze Protocol

**Status:**
Scope Frozen (`2026-12-11`); Pending Developer 1 & Developer 2 Joint Sign-Off (Gate 1)

**Frozen Baseline:**
- `5` canonical Ghaziabad localities (`v0.1-frozen` Current Quality Score, categorical Future Infrastructure, Track A Real Estate).
- Auto-generated evidence inventory (`docs/generated/phase9_evidence_inventory.json`, `0` warnings).
- **Freeze Protocol:** After Gate 1 approval, changes to data, methodology, and scores are prohibited except documented release-blocking defects approved by both developers with required retesting.
- **Public Repo Export Note (D2):** Track B `99acres_*.csv` research files in the internal working repo must be excluded from any public repository/archive release.

**Reference:**
- [Phase 9 Release Scope](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/docs/phase9_release_scope.md)
- [Phase 9 Security & Leakage Audit](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/docs/phase9_repository_security_and_leakage_audit.md)

**Agreed by:**
Pending Developer 1 and Developer 2 Joint Sign-Off.

**Date:**
2026-12-11

---

## Phase 9 — Task 9.4: Final Release Decision, Sunset Plan & Project Closure

**Status:**
Recorded (`2026-12-11`); Pending Developer 1 & Developer 2 Joint Sign-Off (Gate 4)

**Final Decisions:**
1. **Final Release Classification:** **`Internal Demonstration`** (no automatic promotion; transitions to `Limited Controlled Pilot` only after external usability pilot, independent cold-start reproduction, and outside methodology review pass).
2. **Maintain-or-Sunset Decision:** **Option B — Sunset & Archived Mode** (`static_fallback/index.html` + `public_snapshot.json`) as the permanent default, with a bounded 3-month pilot window if hosted.
3. **Methodology & Scope:** Frozen at `v0.1-frozen` across `5` canonical Ghaziabad localities (`16` public datasets, `2` restricted datasets excluded).

**References:**
- [Phase 9 Release Decision](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/docs/phase9_release_decision.md)
- [Phase 9 Maintenance or Sunset Plan](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/docs/phase9_maintenance_or_sunset.md)
- [Phase 9 Completion Report](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/docs/phase9_completion_report.md)

**Agreed by:**
Pending Developer 1 and Developer 2 Joint Sign-Off.

**Date:**
2026-12-11

---

## Phase 7 — Task 7.6: Pre-Registered Homebuyer Usability Pilot Protocol

**Status:**
Frozen Prior to Participant Recruitment (`2026-12-11`)

**Target Sample & Scope:**
- `8–12` participants, including real or prospective NCR homebuyers not affiliated with the developers.
- Usability and comprehension study only; not a statistically representative study of all NCR homebuyers.

**Fixed 10-Task Script:**
1. Find `Vasundhara` or another assigned pilot locality.
2. Open its locality profile and identify what the Current Quality Score includes.
3. Find an unavailable indicator (`Water` or `Power`) and explain what it means.
4. Locate the AQI evidence and identify its geographic resolution (monitoring station).
5. Compare two localities side-by-side.
6. Find school and healthcare accessibility information.
7. Inspect a future infrastructure item and identify its status/evidence (`Proposed`, numeric score suppressed).
8. Find historical real-estate context (`/real-estate`) and distinguish it from a price prediction.
9. Open the methodology and sources/licences/disclaimer pages.
10. Find the `Report a Data Issue` workflow.

**Pre-Registered Comprehension Questions (`>= 80%` Pass Bar Per Question, Reported as `n/N`):**
1. *Does a missing indicator mean it scored zero?* -> **No.** Missing means required data is unavailable or ineligible.
2. *Is the displayed AQI measured at this exact property?* -> **No.** It comes from an identified monitoring station as contextual evidence.
3. *Does the Current Quality Score predict property price growth?* -> **No.** It is a separate assessment of selected neighbourhood-quality indicators.
4. *Does a nearby infrastructure project guarantee direct connectivity?* -> **No.** Proximity does not establish access, completion, or property benefit.
5. *Is the crime figure necessarily specific to this locality?* -> **No.** Crime data is district/metropolitan-level context.
6. *Does the Future Infrastructure Assessment guarantee a project will be completed?* -> **No.** Status and supporting evidence must be checked.
7. *Does an asking price represent a completed property transaction?* -> **No.** Asking prices and transaction prices differ.
8. *Is a city-level housing index the price of this locality?* -> **No.** It is a broader city/regional benchmark, not a locality price.
9. *Does the platform provide a valuation or investment recommendation?* -> **No.** It is an informational research tool.
10. *Does the five-locality pilot represent all of NCR?* -> **No.** It is a limited demonstration scope.

**Feedback Classification:**
- **Critical misunderstanding** | **Major usability issue** | **Minor usability issue** | **Suggestion**
- One focused fix-and-retest round permitted for critical misunderstandings, reporting original and retest results separately.

**Date:**
2026-12-11

---

## Phase 9 — Task 9.4: Final Release Decision, Sunset Plan & Project Closure

**Status:**
Recorded (`2026-12-11`); Pending Developer 1 & Developer 2 Joint Sign-Off (Gate 4)

**Final Decisions:**
1. **Final Release Classification:** **`Internal Demonstration`** (no automatic promotion; transitions to `Limited Controlled Pilot` only after external usability pilot, independent cold-start reproduction, and outside methodology review pass).
2. **Maintain-or-Sunset Decision:** **Option B — Sunset & Archived Mode** (`static_fallback/index.html` + `public_snapshot.json`) as the permanent default, with a bounded 3-month pilot window if hosted.
3. **Methodology & Scope:** Frozen at `v0.1-frozen` across `5` canonical Ghaziabad localities (`16` public datasets, `2` restricted datasets excluded).

**References:**
- [Phase 9 Release Decision](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/docs/phase9_release_decision.md)
- [Phase 9 Maintenance or Sunset Plan](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/docs/phase9_maintenance_or_sunset.md)
- [Phase 9 Completion Report](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/docs/phase9_completion_report.md)

**Agreed by:**
Pending Developer 1 and Developer 2 Joint Sign-Off.

**Date:**
2026-12-11

---

## Phase 8 — Task 8.1: Breadth-versus-Depth Direction Decision

**Status:**
Recorded (`2026-12-11`); Pending Developer 1 & Developer 2 Joint Sign-Off (Gate 1)

**Selected Strategy:**
**Option D — Depth-First (Existing-Locality Depth + Bounded Water/Power Feasibility Audit; Geographic Expansion Deferred)**

**Rationale:**
1. Phase 7's `8–12` external NCR homebuyer usability pilot and live browser Lighthouse/mobile checks remain open and must be completed before expanding scope.
2. The 5 canonical baseline localities (`Vasundhara`, `Vaishali`, `Indirapuram`, `Pratap Vihar`, `Mohan Nagar`) have known evidence weaknesses (`Mohan Nagar` low-confidence metro proxy, `Pratap Vihar` `5.055 km` AQI station distance, unverified OSM school/healthcare completeness) that offer higher homebuyer value to resolve than adding thin new localities.
3. Water availability and power reliability will undergo a bounded official/utility source feasibility audit; if no validated locality-level source exists, no numerical indicator will be invented.
4. A frozen **Locality Eligibility Policy** will be established in Phase 8, while new geographic expansion (`0` localities added in Phase 8) is deferred until baseline depth and pilot comprehension gates pass (per Phase 8 Principle 14).

**Reference:**
- [Phase 8 Pilot Outcome & Direction Review](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/docs/phase8_pilot_outcome_review.md)

**Agreed by:**
Pending Developer 1 and Developer 2 Joint Sign-Off.

**Date:**
2026-12-11

---

## Phase 9 — Task 9.4: Final Release Decision, Sunset Plan & Project Closure

**Status:**
Recorded (`2026-12-11`); Pending Developer 1 & Developer 2 Joint Sign-Off (Gate 4)

**Final Decisions:**
1. **Final Release Classification:** **`Internal Demonstration`** (no automatic promotion; transitions to `Limited Controlled Pilot` only after external usability pilot, independent cold-start reproduction, and outside methodology review pass).
2. **Maintain-or-Sunset Decision:** **Option B — Sunset & Archived Mode** (`static_fallback/index.html` + `public_snapshot.json`) as the permanent default, with a bounded 3-month pilot window if hosted.
3. **Methodology & Scope:** Frozen at `v0.1-frozen` across `5` canonical Ghaziabad localities (`16` public datasets, `2` restricted datasets excluded).

**References:**
- [Phase 9 Release Decision](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/docs/phase9_release_decision.md)
- [Phase 9 Maintenance or Sunset Plan](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/docs/phase9_maintenance_or_sunset.md)
- [Phase 9 Completion Report](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/docs/phase9_completion_report.md)

**Agreed by:**
Pending Developer 1 and Developer 2 Joint Sign-Off.

**Date:**
2026-12-11

---

## Phase 8 — Task 8.3: Frozen Locality Eligibility Policy & Capacity Cap

**Status:**
Frozen (`2026-12-11`); Pending Developer 1 & Developer 2 Joint Sign-Off (Gate 3)

**Policy Version:** `locality_eligibility_v1.0-frozen` (Effective `2026-12-11`)

**Key Frozen Decisions:**
1. **Original-Five Calibration:** All 5 canonical localities (`Vasundhara`, `Vaishali`, `Indirapuram`, `Pratap Vihar`, `Mohan Nagar`) pass without silent exemptions (`Pratap Vihar` and `Mohan Nagar` remain `SCORE_AVAILABLE_WITH_LIMITATIONS`).
2. **Capacity Cap:** Maximum supported locality count for the two-developer team is **frozen at `5` localities** (`~114 hrs/year` estimated maintenance).
3. **Expansion Decision:** **No new localities (`0`) added in Phase 8**; `Noida Sector 62` rejected (cross-district comparability), and Ghaziabad candidates (`Kaushambi`, `Kavi Nagar`, `Raj Nagar Extension`, `Crossings Republik`) deferred under the capacity cap.
4. **Selection-Effect Disclosure:** Any future eligible cohort is a data-availability sample, not representative of NCR.

**Reference:**
- [Phase 8 Expansion & Eligibility Report](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/docs/phase8_expansion_report.md)

**Agreed by:**
Pending Developer 1 and Developer 2 Joint Sign-Off.

**Date:**
2026-12-11

---

## Phase 9 — Task 9.4: Final Release Decision, Sunset Plan & Project Closure

**Status:**
Recorded (`2026-12-11`); Pending Developer 1 & Developer 2 Joint Sign-Off (Gate 4)

**Final Decisions:**
1. **Final Release Classification:** **`Internal Demonstration`** (no automatic promotion; transitions to `Limited Controlled Pilot` only after external usability pilot, independent cold-start reproduction, and outside methodology review pass).
2. **Maintain-or-Sunset Decision:** **Option B — Sunset & Archived Mode** (`static_fallback/index.html` + `public_snapshot.json`) as the permanent default, with a bounded 3-month pilot window if hosted.
3. **Methodology & Scope:** Frozen at `v0.1-frozen` across `5` canonical Ghaziabad localities (`16` public datasets, `2` restricted datasets excluded).

**References:**
- [Phase 9 Release Decision](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/docs/phase9_release_decision.md)
- [Phase 9 Maintenance or Sunset Plan](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/docs/phase9_maintenance_or_sunset.md)
- [Phase 9 Completion Report](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/docs/phase9_completion_report.md)

**Agreed by:**
Pending Developer 1 and Developer 2 Joint Sign-Off.

**Date:**
2026-12-11

---

## Phase 8 — Task 8.4: Pre-Committed Ground-Truth Audit Thresholds

**Status:**
Frozen Prior to Audit Execution (`2026-12-11`)

**Frozen Thresholds:**
1. **Facility Sample Match Rate (Education & Healthcare):** At least `85%` verified match rate (`seed = 42` deterministic sample).
2. **Transit & Green-Space Sample Match Rate:** At least `80%` verified match rate (`seed = 42` deterministic sample).
3. **Strict Evidence Rule:** An unavailable independent second source must **never** be counted as a successful match; unverifiable records are recorded separately.
4. **Audit Failure Rule:** Failing an audit threshold excludes the affected facility-based indicator from numerical scoring (retaining eligible raw evidence with an explicit validation limitation).

**Date:**
2026-12-11

---


---


---

## Phase 9 — Task 9.4: Final Release Decision, Sunset Plan & Project Closure

**Status:**
Recorded (`2026-12-11`); Pending Developer 1 & Developer 2 Joint Sign-Off (Gate 4)

**Final Decisions:**
1. **Final Release Classification:** **`Internal Demonstration`** (no automatic promotion; transitions to `Limited Controlled Pilot` only after external usability pilot, independent cold-start reproduction, and outside methodology review pass).
2. **Maintain-or-Sunset Decision:** **Option B — Sunset & Archived Mode** (`static_fallback/index.html` + `public_snapshot.json`) as the permanent default, with a bounded 3-month pilot window if hosted.
3. **Methodology & Scope:** Frozen at `v0.1-frozen` across `5` canonical Ghaziabad localities (`16` public datasets, `2` restricted datasets excluded).

**References:**
- [Phase 9 Release Decision](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/docs/phase9_release_decision.md)
- [Phase 9 Maintenance or Sunset Plan](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/docs/phase9_maintenance_or_sunset.md)
- [Phase 9 Completion Report](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/docs/phase9_completion_report.md)

**Agreed by:**
Pending Developer 1 and Developer 2 Joint Sign-Off.

**Date:**
2026-12-11

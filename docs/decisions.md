# Project Decisions

Use the requested fields for each major decision. “Pending” means the decision is documented as the current proposal but has not been confirmed by both developers.

## Open decisions

- Finalize numerical indicator weights and normalization curves before Phase 3 scoring engine implementation.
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

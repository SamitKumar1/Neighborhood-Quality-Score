# Indicator Specification Workshop

**Status:** Candidate specification for joint review; not an approved production indicator set. Source coverage and terms in `docs/data-sources.md` are preliminary and must be verified. No numerical weights are set here.

## 1. Keep the three outputs separate

| Output | What it describes | Inputs and boundary |
|---|---|---|
| Current Quality Score | Present-day livability for a locality | Current/recent quality measurements such as environment, safety, services, and accessibility. Does not include property appreciation. |
| Future Score | Potential effect of confirmed infrastructure developments | Project status, timing, locality-specific distance and impact evidence. Proposed projects must remain labeled proposed and uncertain. |
| Real Estate Growth Outlook | Historical property-price trends and potential appreciation | Separate property-price time series and future analysis. Not part of present-day livability; requires its own source and forecasting review. |

## 2. Candidate indicator records

Candidate records use the same fields: indicator name, category, definition, unit, scoring direction, data source, geographic resolution, observation period, update frequency, historical availability, limitations, and inclusion decision. Accessibility indicators are derived metrics; source facility/transport datasets are inputs rather than ready-made scores. “Investigate” means do not include in a production score until the definition and data are reviewed.

### AQI / air pollution

| Field | Description |
|---|---|
| Indicator Name | Ambient air quality (AQI) |
| Category | Environment |
| Definition | Reported AQI value from the selected monitoring station for a stated timestamp or averaging period; retain pollutant and method where available. |
| Unit | AQI index (source scale) |
| Scoring Direction | Lower is better |
| Data Source | CPCB or the actual AQI publisher/station feed; source URL and access terms must be confirmed for the chosen feed. |
| Geographic Resolution | Monitoring station; station-to-locality mapping and distance disclosed. |
| Observation Period | Timestamped reading or explicitly defined averaging period. |
| Update Frequency | Source dependent; potentially hourly/daily. Verify feed cadence and completeness. |
| Historical Availability | Potentially available from source archives; confirm usable archive and retention. |
| Limitations | A nearby station may not represent conditions throughout a locality; outages and siting affect representativeness. |
| Inclusion Decision | Investigate; strong candidate once source access, station selection, and freshness rules are validated. |

### Green-space coverage / access

| Field | Description |
|---|---|
| Indicator Name | Public green-space coverage (candidate) |
| Category | Environment / public space |
| Definition | Share of locality land area covered by verified, publicly accessible parks/green spaces. Access distance may be a separate indicator. |
| Unit | Percentage of locality area; access variant in metres or kilometres |
| Scoring Direction | Higher coverage/accessibility is better |
| Data Source | OpenStreetMap park/garden features and GDA planning data (`https://www.openstreetmap.org`, `https://gdaghaziabad.com`); confirm boundary and licensing conditions. |
| Geographic Resolution | Feature polygons/points intersected with locality boundary; derived at locality level. |
| Observation Period | Dataset extraction date and locality-boundary vintage. |
| Update Frequency | OSM edits are continuous; planning data follows statutory updates. |
| Historical Availability | OSM edit history may support retrospective review; completeness and access need validation. |
| Limitations | Private lawns may be mistaken for public parks; map completeness and maintenance/usable access are not captured. |
| Inclusion Decision | Investigate; candidate after public access and boundary validation. |

### Crime / safety

| Field | Description |
|---|---|
| Indicator Name | Reported crime rate (definition pending) |
| Category | Safety |
| Definition | Count or rate of a specified set of reported offences over a stated period; denominator and offence categories must be defined. |
| Unit | Cases per period, preferably rate per 100,000 residents if a defensible population denominator exists |
| Scoring Direction | Lower is generally better, subject to reporting and offence-definition caveats |
| Data Source | UP Police or an official NCRB/state dataset; exact dataset and URL remain to be confirmed. |
| Geographic Resolution | May be district or police-station jurisdiction; retain source geography and never label as locality measured. |
| Observation Period | Calendar/fiscal year or source reporting period. |
| Update Frequency | Annual or source-specific; verify. |
| Historical Availability | Unknown until selected official series is inspected. |
| Limitations | Under-reporting, changes in definitions/reporting, jurisdiction boundaries, and lack of locality-level population denominators. |
| Inclusion Decision | Investigate; do not score at locality level without valid localized data. District-level data may only be shown with explicit district resolution. |

### Water availability

| Field | Description |
|---|---|
| Indicator Name | Household water-supply reliability |
| Category | Infrastructure / essential services |
| Definition | Share of households receiving water to an agreed service standard (frequency, hours, or continuity); standard and survey method must be specified. |
| Unit | Percentage of surveyed households meeting standard, or hours/day if reliably measured |
| Scoring Direction | Higher reliability is better |
| Data Source | Local authority/utility records or a documented representative survey; no validated pilot source identified yet. |
| Geographic Resolution | Locality if source/survey supports it; otherwise report actual coarser geography. |
| Observation Period | Survey or administrative reporting period. |
| Update Frequency | Source dependent; not established. |
| Historical Availability | Not established. |
| Limitations | No verified consistent locality series; self-reported data can be biased and intermittent. Missing values must remain missing. |
| Inclusion Decision | Investigate; exclude from scoring until a comparable source and definition exist. |

### School accessibility

| Field | Description |
|---|---|
| Indicator Name | Access to schools (candidate) |
| Category | Accessibility / education |
| Definition | Network distance or travel time from a defined locality reference/origin set to qualifying schools; school eligibility criteria must be specified. |
| Unit | Metres/kilometres or minutes; report method |
| Scoring Direction | Shorter distance/time is better; adequate choice/capacity may require a separate measure. |
| Data Source | UDISE+ / Data.gov.in for school attributes and coordinates, supplemented by validated routing/network data. |
| Geographic Resolution | Facility point coordinates; derived for locality. |
| Observation Period | Dataset release/extraction date; school status reference year. |
| Update Frequency | Source inventory indicates annual; verify current publication cadence. |
| Historical Availability | Source inventory suggests records from 2018; confirm comparable geocoded historical snapshots. |
| Limitations | Coordinates/status may be incomplete; distance alone does not measure quality, admissions, fees, or capacity. |
| Inclusion Decision | Investigate; candidate after geocoding, eligibility, and routing methods are reviewed. |

### Healthcare accessibility

| Field | Description |
|---|---|
| Indicator Name | Access to healthcare facilities (candidate) |
| Category | Accessibility / healthcare |
| Definition | Network distance/time to qualifying, operational facilities, with facility type and emergency capability defined. |
| Unit | Metres/kilometres or minutes |
| Scoring Direction | Shorter distance/time is generally better; capacity and service availability matter. |
| Data Source | ABDM Facility Registry / National Health Portal (`https://facility.abdm.gov.in`); verify access, completeness, and use terms. |
| Geographic Resolution | Facility point or pin code; derived to locality only where geocoding is credible. |
| Observation Period | Registry snapshot date and facility status date. |
| Update Frequency | Source inventory indicates quarterly/dynamic; verify. |
| Historical Availability | Source inventory claims history from 2021; confirm snapshots and stable identifiers. |
| Limitations | Registration does not guarantee current operation, emergency readiness, capacity, or quality; geocodes may be approximate. |
| Inclusion Decision | Investigate; candidate after facility status and service criteria validation. |

### Metro / rapid-transit accessibility

| Field | Description |
|---|---|
| Indicator Name | Access to active rapid transit |
| Category | Accessibility / transportation |
| Definition | Network distance or travel time to the nearest operational station, optionally with service frequency as a distinct measure. Exclude planned stations from current access. |
| Unit | Metres/kilometres or minutes; frequency in services per time unit if used |
| Scoring Direction | Shorter access time/distance and higher reliable service are better |
| Data Source | DMRC and NCRTC official station/service information (`https://www.delhimetrorail.com`, `https://ncrtc.in`); confirm feed and reuse terms. |
| Geographic Resolution | Station/entrance point and route/line; derived for locality. |
| Observation Period | Service snapshot/date; planned-project status separately dated. |
| Update Frequency | Verify; do not assume real-time GTFS availability. |
| Historical Availability | Historical schedules/routes need verification; not assumed complete. |
| Limitations | Entrance selection, walking routes, feeder access, service disruption, and planned-versus-operating status. |
| Inclusion Decision | Investigate; candidate for current score using verified active service; planned infrastructure belongs to Future Score. |

### Flood risk

| Field | Description |
|---|---|
| Indicator Name | Flood exposure/risk (definition pending) |
| Category | Environment / resilience |
| Definition | Exposure to documented flood events or modeled inundation under a specified scenario; observed events and modeled risk must remain distinct. |
| Unit | Event frequency, exposed area percentage, or stated model class (choose one per source) |
| Scoring Direction | Lower exposure/risk is better |
| Data Source | No validated locality pilot source identified; investigate official drainage/flood records and credible geospatial datasets. |
| Geographic Resolution | Event point/area or modeled grid/polygon; aggregate to locality only with method disclosed. |
| Observation Period | Event dates or model scenario/vintage. |
| Update Frequency | Unknown/source-dependent. |
| Historical Availability | Unknown until source is selected. |
| Limitations | Reporting gaps and model uncertainty; absence of recorded floods is not proof of no risk. |
| Inclusion Decision | Investigate; exclude until a credible, documented source is selected. |

### Power reliability

| Field | Description |
|---|---|
| Indicator Name | Electricity supply reliability |
| Category | Infrastructure / utilities |
| Definition | Outage duration/frequency or share of time supply is available, with planned/unplanned outage definitions specified. |
| Unit | Outage hours per period, interruption count, or availability percentage |
| Scoring Direction | Fewer/shorter outages or higher availability is better |
| Data Source | Utility/regulator service records or representative locality survey; no validated comparable pilot source identified. |
| Geographic Resolution | Feeder/substation/locality depending on source; preserve actual level. |
| Observation Period | Explicit reporting period. |
| Update Frequency | Unknown/source-dependent. |
| Historical Availability | Unknown. |
| Limitations | Feeder boundaries may not match localities; outage reporting and customer-level variation. |
| Inclusion Decision | Investigate; exclude until source and geographic fit are demonstrated. |

### Road connectivity

| Field | Description |
|---|---|
| Indicator Name | Road connectivity (candidate input) |
| Category | Accessibility / transportation |
| Definition | A defined network measure such as intersection density or access time to major roads; road-class counts alone are not a livability score. |
| Unit | Intersections/km², network distance, or minutes, depending on chosen measure |
| Scoring Direction | Depends on definition; direction must be set per measure (more roads are not always better). |
| Data Source | OpenStreetMap road network (`https://www.openstreetmap.org`); verify coverage and ODbL compliance. |
| Geographic Resolution | Vector road segments; derived for locality. |
| Observation Period | Extract timestamp; historical edits may exist but do not guarantee complete snapshots. |
| Update Frequency | Continuous community edits; operational extract cadence is project-defined. |
| Historical Availability | OSM history is available in principle; pilot completeness must be assessed. |
| Limitations | Completeness, access restrictions, congestion, road condition, and pedestrian safety are not reliably captured by the base road layer. |
| Inclusion Decision | Investigate; do not score until one interpretable measure and validation process are chosen. |

## 3. Data-quality and explainability principles

1. **Normalize before combining.** Indicators have different units and scales; never add raw AQI, percentages, counts, or distances. Document a common-scale transformation and reference population/period before production scoring.
2. **Account for direction.** Declare whether higher or lower is favorable for each exact measure and invert/transform accordingly.
3. **Missing is not zero.** Represent unavailable, suppressed, or stale observations explicitly as missing with a reason/status; do not impute zero by default.
4. **Preserve source geography.** Store actual resolution (station, district, locality, etc.) and source reference. District-level crime must never be labeled locality-level.
5. **Show coverage and confidence.** Communicate how much data is available, source reliability, freshness, and limitations. Scores based on different coverage must not imply equal confidence.
6. **Keep results explainable.** Retain source measurements, dates/periods, transformations, and methodology version so users can inspect why a locality received a result.
7. **No numerical weights are approved in this workshop.** Final inclusion, normalization, confidence thresholds, and weighting require joint review before implementation.

## 4. Joint review checklist

- [ ] Agree exact definitions, units, and direction for each included indicator.
- [ ] Verify source URLs, terms, coverage, cadence, and history against actual source material.
- [ ] Validate geographic resolution and pilot locality coverage.
- [ ] Agree missing/stale handling and data-quality thresholds.
- [ ] Keep property appreciation outside Current Quality Score.
- [ ] Record both developers' approval and date before treating candidates as production indicators.

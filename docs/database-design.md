# Initial Database Design and Conceptual ERD

**Project:** Neighbourhood Quality Score for NCR Homebuyers  
**Phase:** Phase 1 — Foundation and Planning  
**Status:** Proposed conceptual design; Developer 1 and Developer 2 sign-off pending  
**Database target:** PostgreSQL + PostGIS  
**Scope:** V1 locality scoring and source observations; no physical schema or SQLAlchemy models

## 1. Purpose and design decisions

This document defines the initial entities, attributes, keys, relationships, and data rules needed to support locality-level V1 scoring. It is a conceptual model, not a migration or implementation specification.

V1 scoring units are **localities**, not 500 m × 500 m grid cells. The five pilot localities specified for this design are Vasundhara, Vaishali, Indirapuram, Pratap Vihar, and Mohan Nagar. This unit matches the homebuyer comparison experience and avoids implying a finer level of accuracy than the available data supports. Individual source observations retain their real source geography even when displayed for a locality.

The current quality score, future infrastructure impact, and real estate growth outlook are separate product outputs. Property appreciation must not be incorporated into the current quality score. This initial model stores source observations and project-to-locality impact context; dedicated score-result, historical price, and prediction entities can be designed when those features are implemented.

**Pilot list reconciliation:** `docs/data-sources.md` currently lists Indirapuram, Vaishali, Vasundhara, Raj Nagar Extension, and Crossings Republik. That differs from the five pilot localities in this task brief. The names above follow the task brief; the team should reconcile the source inventory before seeding production data.

## 2. Entities, attributes, and keys

Types below are conceptual. Exact PostgreSQL types, enum implementation, nullability, and indexes belong in physical schema design.

### 2.1 Districts

Represents administrative districts used to describe locality ownership and district-level observations.

| Attribute | Key | Description |
|---|---|---|
| district_id | PK | Unique district identifier |
| name |  | District name |
| state |  | State name |
| boundary |  | Optional PostGIS polygon or multipolygon |

### 2.2 Localities

The central V1 scoring entity. Boundary geometry is optional until reliable locality boundaries are available.

| Attribute | Key | Description |
|---|---|---|
| locality_id | PK | Unique locality identifier |
| name |  | Locality name |
| city |  | City name |
| district_id | FK → Districts.district_id | Associated district |
| boundary |  | Optional PostGIS polygon or multipolygon |
| created_at |  | Record creation timestamp |
| updated_at |  | Last update timestamp |

### 2.3 Indicators

Defines a metric independently of any observed value. Examples include AQI, green cover, crime, water availability, power reliability, school accessibility, healthcare accessibility, metro accessibility, and flood risk.

| Attribute | Key | Description |
|---|---|---|
| indicator_id | PK | Unique indicator identifier |
| name |  | Indicator name |
| category |  | Domain such as environment, safety, or infrastructure |
| unit |  | Default/display unit |
| description |  | Meaning and interpretation |
| direction |  | Whether a higher value is favorable or unfavorable |
| is_active |  | Whether currently used |

### 2.4 Data Sources

Records provenance for measurements, station metadata, and infrastructure project information.

| Attribute | Key | Description |
|---|---|---|
| source_id | PK | Unique source identifier |
| source_name |  | Dataset, portal, or source name |
| publisher |  | Publishing organization |
| source_url |  | Original source URL |
| update_frequency |  | Expected source refresh cadence |
| methodology |  | Relevant collection or calculation methodology |
| created_at |  | Record creation timestamp |

### 2.5 Measurements

Stores an observation considered for a locality. `locality_id` says which locality the application associates it with; source geography fields record where the observation actually originated. A station reading can therefore be associated with a nearby locality without being described as measured inside it.

| Attribute | Key | Description |
|---|---|---|
| measurement_id | PK | Unique observation identifier |
| locality_id | FK → Localities.locality_id | Locality for which the observation is considered |
| indicator_id | FK → Indicators.indicator_id | Measured indicator |
| source_id | FK → Data Sources.source_id | Provenance source |
| value |  | Recorded numeric or otherwise typed value; absent data is not zero |
| unit |  | Unit as recorded or normalized |
| geographic_resolution |  | Original observation resolution: `society`, `locality`, `district`, or `monitoring_station` |
| source_station_id | Nullable FK → Monitoring Stations.station_id | Actual station, when resolution is monitoring station |
| source_district_id | Nullable FK → Districts.district_id | Actual district, when resolution is district |
| observed_at |  | Timestamp for an instantaneous observation |
| observed_period_start |  | Start of a period-based observation |
| observed_period_end |  | End of a period-based observation |
| collected_at |  | When the application collected the record |
| data_quality_status |  | Verification or quality state |
| notes |  | Qualifications or limitations |

The resolution describes the source measurement/reporting geography, not the locality page where a value appears. District crime data remains district-level; an AQI reading remains monitoring-station-level and references its actual station. The explicit nullable station and district foreign keys preserve referential integrity; do not replace them with an unvalidated polymorphic source ID. Society-level resolution may be represented in V1 without creating a Society entity or scoring societies.

### 2.6 Monitoring Stations

Represents a physical monitoring location, rather than a generic source. A station may provide multiple observations over time.

| Attribute | Key | Description |
|---|---|---|
| station_id | PK | Unique station identifier |
| station_name |  | Station name |
| latitude |  | Latitude, if stored separately |
| longitude |  | Longitude, if stored separately |
| location |  | PostGIS geographic point |
| parameters_measured |  | Parameters such as PM2.5, PM10, NO2 |
| is_active |  | Whether operational |
| source_id | FK → Data Sources.source_id | Source/organization providing station information |

### 2.7 Station-Locality Mapping

Associates stations with localities for transparent coverage and distance reporting. Multiple stations may map to one locality and vice versa.

| Attribute | Key | Description |
|---|---|---|
| station_id | PK, FK → Monitoring Stations.station_id | Associated station |
| locality_id | PK, FK → Localities.locality_id | Associated locality |
| assignment_method |  | E.g. nearest station or manual assignment |
| distance_km |  | Distance used for the association |
| assigned_at |  | Assignment creation timestamp |
| valid_from |  | Optional mapping validity start |
| valid_to |  | Optional mapping validity end |

The composite primary key is `(station_id, locality_id)`. If mapping history must retain multiple assignments for the same pair, a later physical design should use a surrogate key or include a validity/version attribute in the key while enforcing non-overlapping validity.

### 2.8 Infrastructure Projects

Stores planned, approved, under-construction, or completed projects such as RRTS, metro extensions, highways, and flyovers.

| Attribute | Key | Description |
|---|---|---|
| project_id | PK | Unique project identifier |
| project_name |  | Project name |
| project_type |  | Metro, highway, RRTS, etc. |
| project_status |  | Proposed, approved, under construction, completed |
| start_date |  | Start date, if known |
| expected_completion_date |  | Expected completion date |
| actual_completion_date |  | Actual completion date, if known |
| source_id | FK → Data Sources.source_id | Source for project information |
| description |  | Project details |

### 2.9 Project-Locality Impact

Associates projects with affected localities and records the relevant impact context. For long corridors, distance should refer to the relevant station, interchange, or segment where possible.

| Attribute | Key | Description |
|---|---|---|
| project_id | PK, FK → Infrastructure Projects.project_id | Project |
| locality_id | PK, FK → Localities.locality_id | Affected locality |
| distance_km |  | Distance to relevant project feature |
| impact_type |  | Connectivity, accessibility, etc. |
| impact_description |  | Explanation of the anticipated or observed impact |

The composite primary key is `(project_id, locality_id)`.

## 3. Conceptual ERD

![Conceptual entity relationship diagram](diagrams/database-erd.png)

```mermaid
erDiagram
    DISTRICTS ||--o{ LOCALITIES : contains
    LOCALITIES ||--o{ MEASUREMENTS : considered_for
    INDICATORS ||--o{ MEASUREMENTS : defines
    DATA_SOURCES ||--o{ MEASUREMENTS : provides
    DISTRICTS o|--o{ MEASUREMENTS : source_geography
    MONITORING_STATIONS o|--o{ MEASUREMENTS : source_geography
    DATA_SOURCES ||--o{ MONITORING_STATIONS : describes
    MONITORING_STATIONS ||--o{ STATION_LOCALITY_MAPPING : mapped_through
    LOCALITIES ||--o{ STATION_LOCALITY_MAPPING : mapped_through
    DATA_SOURCES ||--o{ INFRASTRUCTURE_PROJECTS : provides
    INFRASTRUCTURE_PROJECTS ||--o{ PROJECT_LOCALITY_IMPACT : affects
    LOCALITIES ||--o{ PROJECT_LOCALITY_IMPACT : impacted_by
```

The optional district/station ends on the measurement relationships reflect that the foreign keys are nullable generally, but required when the corresponding source resolution applies. The ERD omits implementation detail such as checks, indexes, timestamps, and the exact exclusive-or rule for observation dates.

## 3.1 Required use-case checks

| Example | Representation | Why resolution remains accurate |
|---|---|---|
| Vaishali AQI 120, Station X, 3 km away | Measurement points to Vaishali, AQI, source, and `source_station_id = Station X`; Station-Locality Mapping records the assignment and 3 km distance. | `geographic_resolution = monitoring_station` identifies the original station geography. |
| Vasundhara district crime statistic from Ghaziabad | Measurement points to Vasundhara as the locality considered and `source_district_id = Ghaziabad`. | `geographic_resolution = district` prevents presenting it as measured specifically within Vasundhara. |
| Vaishali average property price ₹9,000/sqft for Q3 2025 | Measurement references the property-price indicator and Vaishali; `observed_period_start` and `observed_period_end` encode Q3 2025. | `geographic_resolution = locality` preserves the source's locality-level scope. It remains a period observation and is not included in the Current Quality Score. |

Missing observations remain absent rather than being stored as zero. The schema can represent each example without changing its original geographic resolution.

## 4. Relationships and cardinalities

| Relationship | Cardinality | Implementation |
|---|---|---|
| District → Localities | One-to-many | `Localities.district_id` |
| Locality → Measurements | One-to-many | `Measurements.locality_id` |
| Indicator → Measurements | One-to-many | `Measurements.indicator_id` |
| Data Source → Measurements | One-to-many | `Measurements.source_id` |
| District → Measurements | One-to-many, optional per measurement | `Measurements.source_district_id` |
| Monitoring Station → Measurements | One-to-many, optional per measurement | `Measurements.source_station_id` |
| Data Source → Monitoring Stations | One-to-many | `Monitoring Stations.source_id` |
| Monitoring Station ↔ Locality | Many-to-many | Station-Locality Mapping junction |
| Data Source → Infrastructure Projects | One-to-many | `Infrastructure Projects.source_id` |
| Infrastructure Project ↔ Locality | Many-to-many | Project-Locality Impact junction |

## 5. Data integrity and provenance rules

1. Every measurement references an existing locality, indicator, and data source.
2. Every measurement records its original geographic resolution.
3. A measurement with `geographic_resolution = district` must reference its source district; a measurement with `geographic_resolution = monitoring_station` must reference its source station. Other resolutions must not be misrepresented by those references.
4. `value` absence, missing measurements, and unavailable indicators are not encoded as zero. Scoring must apply the separate documented missing-data policy.
5. An instantaneous observation has `observed_at` set and both period fields unset. A period observation has `observed_at` unset, both period fields set, and `observed_period_start <= observed_period_end`. Exactly one mode is allowed.
6. `collected_at` is ingestion time and must not be confused with observation time or period.
7. Station-Locality Mapping and Project-Locality Impact prevent duplicate pairs under their stated composite keys.
8. Distances are non-negative; their measured target/method should be documented where relevant.
9. Locality and station geometry use appropriate PostGIS types and a documented coordinate reference system. District boundaries are optional when reliable geometry is unavailable.
10. Retain source URL/publisher, observation date or period, quality state, and relevant limitations so displayed results can be traced to their origin.

## 6. Product outputs and scope boundary

- **Current Quality Score:** derived from eligible current measurements using the versioned scoring methodology. It represents present-day livability.
- **Future Score:** a separate output that may account for confirmed infrastructure project impacts and status. A proposed project must not be presented as completed/current infrastructure.
- **Real Estate Growth Outlook:** a separate future feature for historical property prices and appreciation analysis. Price trends are excluded from Current Quality Score. Dedicated price-series and forecast entities are outside this initial entity set and require a later design.

The measurement model supports instantaneous and period observations, so it can represent quarterly observations where appropriate, but it does not by itself define a property-price model, score result, or prediction model.

## 7. Physical design follow-up

Before implementing SQLAlchemy models and PostgreSQL/PostGIS tables, decide exact enum/check-constraint strategy, geometry SRIDs and spatial indexes, timestamp timezone convention, measurement value typing, quality-status vocabulary, mapping-history key strategy, and retention/versioning rules. These are implementation choices and do not change the conceptual relationships above.

## 8. Review and approval

| Review item | Status |
|---|---|
| Entity list and attributes documented | Ready for review |
| PKs, FKs, cardinalities, and ERD documented | Ready for review |
| Geographic provenance and observation-period rules documented | Ready for review |
| V1 locality-level unit and no-grid decision documented | Proposed |
| Developer 1 approval | Pending |
| Developer 2 approval | Pending |


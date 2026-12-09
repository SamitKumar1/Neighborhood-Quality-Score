# Database Entity Relationship Diagram (Task 3.2)

**Target:** PostgreSQL 16 + PostGIS 3.4 (`EPSG:4326`)  
**Migration:** `backend/alembic/versions/c027bfa21d6e_initial_schema.py`  
**Total Tables:** 20 (5 Core, 11 Indicator & Accessibility, 2 Future Infrastructure, 2 Scoring Support)

```mermaid
erDiagram
    data_sources ||--o{ source_datasets : "provides"
    source_datasets ||--o{ data_ingestion_runs : "loaded_by"
    source_datasets ||--o{ data_quality_checks : "checked_for"
    data_ingestion_runs ||--o{ data_quality_checks : "produces"

    source_datasets ||--o{ aqi_stations : "defines"
    aqi_stations ||--o{ aqi_observations : "records"
    source_datasets ||--o{ aqi_observations : "sources"
    data_ingestion_runs ||--o{ aqi_observations : "loads"

    source_datasets ||--o{ education_facilities : "sources"
    source_datasets ||--o{ healthcare_facilities : "sources"
    source_datasets ||--o{ green_spaces : "sources"
    source_datasets ||--o{ transit_infrastructure : "sources"

    localities ||--o{ green_cover_observations : "measured_for"
    localities ||--o{ locality_accessibility : "measures_to"
    aqi_stations ||--o{ locality_accessibility : "target_aqi"
    education_facilities ||--o{ locality_accessibility : "target_edu"
    healthcare_facilities ||--o{ locality_accessibility : "target_hc"
    green_spaces ||--o{ locality_accessibility : "target_green"
    transit_infrastructure ||--o{ locality_accessibility : "target_transit"

    source_datasets ||--o{ crime_observations : "sources"
    localities ||--o{ property_price_observations : "observed_in"
    source_datasets ||--o{ property_price_observations : "sources"
    source_datasets ||--o{ market_benchmarks : "sources"

    source_datasets ||--o{ infrastructure_projects : "sources"
    infrastructure_projects ||--o{ project_locality_impact : "impacts"
    localities ||--o{ project_locality_impact : "affected_by"

    localities ||--o{ score_snapshots : "scored_in"
    score_snapshots ||--o{ score_components : "composed_of"

    localities {
        uuid id PK
        string locality_code UK
        string name UK
        geometry reference_point_geom
        geometry boundary_geom
        string coordinate_confidence
        string boundary_availability_status
    }
    data_sources {
        uuid id PK
        string source_code UK
        string organization
        string license_type
    }
    source_datasets {
        uuid id PK
        uuid source_id FK
        string dataset_code UK
        string scoring_eligibility
        string ml_eligibility
        string publication_eligibility
    }
    infrastructure_projects {
        uuid id PK
        string project_code UK
        string infrastructure_type
        string status
        date expected_operational_date
        date actual_operational_date
    }
    project_locality_impact {
        uuid id PK
        uuid project_id FK
        uuid locality_id FK
        numeric distance_km
        string distance_method
        string impact_type
        string impact_confidence
    }
    transit_infrastructure {
        uuid id PK
        string infra_code UK
        string infra_type
        string operational_status
        geometry geom
    }
```

# Architecture & Data Decisions

## Decision: Crime and Safety Data — V1 Geographic Resolution

**Status:** Accepted for V1  
**Date:** 2 December 2026  

### Decision
Crime statistics will be presented only as **Ghaziabad district-level** or **metropolitan-city-level** contextual information. **No locality-level crime score will be generated** for Vasundhara, Vaishali, Indirapuram, Pratap Vihar, or Mohan Nagar.

### Evidence
- Historical UP SCRB district data: `2010–2016` (`46` rows).
- Historical NCRB district data: `2014–2022` (`1,065` rows).
- NCRB metropolitan-city data: `2020–2022` (`144` rows).
- `15` matched UP SCRB / NCRB comparisons for `2014–2016` showed zero mismatches ([source_differences.csv](file:///Users/samitkumar/Desktop/Dataset%20Collection/ghaziabad_crime_data/source_differences.csv)).
- Final audit passed all seven programmatic checks ([crime_validation_summary.csv](file:///Users/samitkumar/Desktop/Dataset%20Collection/ghaziabad_crime_data/crime_validation_summary.csv), [crime_final_audit.md](file:///Users/samitkumar/Desktop/Dataset%20Collection/ghaziabad_crime_data/crime_final_audit.md)).
- All `1,255` extracted records in [ghaziabad_crime_by_year.csv](file:///Users/samitkumar/Desktop/Dataset%20Collection/ghaziabad_crime_data/ghaziabad_crime_by_year.csv) have report and page/row provenance ([sources.md](file:///Users/samitkumar/Desktop/Dataset%20Collection/ghaziabad_crime_data/sources.md)).

### Rules
1. District and metropolitan-city observations must remain separate (`area_type = district` vs. `area_type = city`).
2. District-level totals must never be distributed across individual localities.
3. UP SCRB `LL & SA` data from `2010–2015` must not be trended against `2016` without accounting for the scope change.
4. IPC and BNS categories must not be compared blindly across the July 2024 transition.
5. Missing or unextracted values (including [flagged_cells.csv](file:///Users/samitkumar/Desktop/Dataset%20Collection/ghaziabad_crime_data/flagged_cells.csv)) must never be interpreted as zero.
6. No police-station-level or locality-level safety indicator will be generated without sufficiently reliable statistics and verified geographic boundaries.

### Future Expansion Requirements
- Obtain newer official district-level reports (`2023–2024+`).
- Investigate police-station-level crime statistics.
- Obtain verified police jurisdiction boundaries.
- Reassess locality-level feasibility when better geographic data becomes available.

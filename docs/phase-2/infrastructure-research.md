# Infrastructure Project Source Research

**Status:** Verified for V1 (Operational/Completed transit & road projects separated from Proposed extensions; `45` Project–Locality links validated).  
**Detailed evidence:** `backend/research/infrastructure/docs/infrastructure_feasibility_report.md`, `backend/research/infrastructure/data/processed/locality_transit_accessibility.csv`, and `backend/research/infrastructure/data/processed/project_locality_impact_sample.csv`

## Research questions

- **Which primary agency sources establish project identity, route/station geometry, status, dates, and revisions?**
  Official status and operational/completion dates come from **NCRTC / PIB** (Namo Bharat RRTS), **DMRC / PIB** (Blue & Red Line Metro), **NHAI / PIB** (Delhi–Meerut Expressway `NE3`), and **GDA** (Hindon Elevated Road & Metro DPR filings). Because agency websites do not publish open GeoJSON APIs, **OpenStreetMap (Overpass API)** provides verified `EPSG:4326` station points (`38` deduplicated Metro/RRTS stations) and road centerlines.
- **How are proposed, approved, under-construction, and operational projects distinguished?**
  Every project in `projects_register.csv` is strictly classified as `Proposed`, `Approved`, `Under construction`, `Operational`, or `Completed`. Proposed DPR corridors (`INFRA-08` Noida Electronic City–Sahibabad; `INFRA-09` Vaishali–Mohan Nagar/Gokulpuri) are flagged `eligible_for_current_score = False` and excluded from Current Quality Score.
- **Which project feature is relevant to each locality (station, interchange, segment), and how is distance measured?**
  Straight-line WGS84 (`EPSG:4326`) geodesic distances (`geopy.distance.geodesic`) from canonical locality points to nearest project station (e.g., `Vaishali` `0.552 km`, `Noida Electronic City` `1.499 km` from Indirapuram, `Sahibabad` RRTS `0.910 km` from Vasundhara) or nearest expressway/elevated-road alignment (`DME/NE3` `0.399 km` from Pratap Vihar; `Hindon Elevated Road` `0.220 km` from Vasundhara).
- **What evidence supports completion dates and historical status as-of a past date?**
  Official inauguration/opening dates are recorded separately from announcement dates (`Vaishali` `2011-07-14`, `Hindon Elevated` `2018-03-30`, `Red Line` `2019-03-08`, `DME full` `2021-04-01`, `RRTS Priority Sahibabad–Duhai` `2023-10-20`, `RRTS Full incl. Anand Vihar` `2026-02-22`) so historical ML features avoid look-ahead leakage.

## Candidate source records

| Project / dataset | Agency / URL | Geometry / locality links | Status and date evidence | Update / history | Limitations | Finding |
|---|---|---|---|---|---|---|
| DMRC Blue & Red Lines (`INFRA-01..03`) | DMRC / PIB (`https://www.delhimetrorail.com`) + OSM | Point stations (`32` Metro stations); links all 5 localities (`0.000–2.955 km` nearest) | Operational (`2011-07-14`, `2019-03-08`, `2019-03-09`) | Static network updates; OSM snapshot | Straight-line distance ≠ walking/road route; Mohan Nagar (`0.000 km`) uses station proxy | **Verified (Current Quality + ML)** |
| Namo Bharat RRTS (`INFRA-04..05`) | NCRTC / PIB (`https://ncrtc.in`) + OSM (`network=RapidX`) | Point stations (`Sahibabad`, `Ghaziabad`, `Guldhar`, `Anand Vihar`, `New Ashok Nagar`) | Operational (`2023-10-20` priority; `2026-02-22` full corridor) | Official milestones + OSM snapshot | OSM still tags `network=RapidX`; post-2023/2026 dates limit pre-2023 ML overlap | **Verified (Current Quality + Time-gated ML)** |
| Hindon Elevated Road & DME (`INFRA-06..07`) | GDA / NHAI / PIB (`https://nhai.gov.in`, `https://gdaghaziabad.com`) + OSM | Vector `LineString` corridors (`0.220–4.782 km`) | Completed (`2018-03-30` Hindon; `2021-04-01` DME) | Static infrastructure | Proximity to alignment ≠ nearest ramp/entry point | **Verified (Current Quality + ML)** |
| Proposed Ghaziabad Metro Extensions (`INFRA-08..09`) | DMRC / GDA (`https://gdaghaziabad.com`) | Unverified alignment; mapped to target localities without distance | `Proposed` (DPR stage; pending sanction) | Irregular press/agency releases | Not approved or funded; must not appear as confirmed | **Conditional (Future Score only)** |

Use one project record linked to multiple localities with locality-specific impact details (`project_locality_impact_sample.csv`). Keep future infrastructure impact separate from current quality and enforce `actual_completion_date` gating during Task 2.11 temporal-alignment review.
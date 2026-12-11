# Phase 7 — Task 7.5: Public Data "As-Of" Inventory

**Document ID:** `docs/phase7_data_as_of_inventory.md`  
**Last Verified Against PostgreSQL:** `2026-12-11`  
**Pilot Scope:** 5 Canonical Ghaziabad Localities (`Vasundhara`, `Vaishali`, `Indirapuram`, `Pratap Vihar`, `Mohan Nagar`)

> **Important Freshness Note:** Datasets in this pilot have distinct observation windows and update cadences. **None** of the public V1 scores are live real-time feeds; all scores reflect the frozen `v0.1-frozen` (`score_as_of_date = 2026-12-01`) baseline. Observation dates and coverage are surfaced in the UI via `/sources` and locality profiles.

---

## 1. Public Datasets (`publication_eligibility = public_with_attribution`)

| Dataset Code | Source Organization | Observation Period | Last Verified / Updated | Coverage | Expected Cadence | Validation / Scoring Status | Known Limitations | Next Review |
|---|---|---|---|---|---|---|---|---|
| `osm_validated_localities_v1` | OSM Contributors | `2026-12-01` – `2026-12-06` | `2026-12-06` | Ghaziabad NCR | Static V1 pilot reference | `eligible` | No official ward polygons; Mohan Nagar uses `low`-confidence metro proxy | `2027-03-01` (post-pilot) |
| `cpcb_historical_24h_v1` | CPCB / UPPCB | `2021-01-01` – `2026-11-30` | `2026-12-09` | Ghaziabad NCR | Annual / seasonal batch | `conditional` | Station-level only; Pratap Vihar nearest station is `5.055 km` away | `2027-03-01` |
| `cpcb_historical_1h_vasundhara_2022_v1` | CPCB / UPPCB | `2022-01-01` – `2022-12-31` | `2026-12-09` | Ghaziabad NCR | Historical archive (static) | `conditional` | Single-station 2022 archive; not used in V1 central score | Static archive |
| `datagovin_realtime_aqi_v1` | CPCB / data.gov.in | `2026-12-01` | `2026-12-09` | Ghaziabad NCR | On-demand research snapshot | `conditional` | Point-in-time snapshot; not polled live in V1 | `2027-03-01` |
| `aqi_station_locality_distances_v1` | Project / CPCB | `2026-12-06` | `2026-12-09` | Ghaziabad NCR | Recomputed on station/coord change | `eligible` | Straight-line WGS84 geodesic distance | `2027-03-01` |
| `sentinel2_ndvi_v1` | Copernicus / ESA | `2021-10-11` – `2026-11-29` | `2026-12-09` | Ghaziabad NCR | Post-monsoon (`Oct 15–Nov 30`) | `conditional` | Cloud-masked (`<=15%`); `500m`/`1km` circular buffer | Post-monsoon `2027` |
| `osm_green_spaces_v1` | OSM Contributors | `2026-12-05` | `2026-12-09` | Ghaziabad NCR | Periodic OSM snapshot | `conditional` | Crowd-mapped park coverage varies | `2027-03-01` |
| `osm_education_v1` | OSM Contributors | `2026-12-03` | `2026-12-09` | Ghaziabad NCR | Periodic OSM snapshot | `conditional` | Measures proximity/count, not school quality | `2027-03-01` |
| `osm_healthcare_v1` | OSM Contributors | `2026-12-03` | `2026-12-09` | Ghaziabad NCR | Periodic OSM snapshot | `conditional` | Measures proximity/count, not bed/care quality | `2027-03-01` |
| `osm_transit_stations_v1` | OSM Contributors | `2026-12-06` | `2026-12-09` | Ghaziabad NCR | Periodic OSM snapshot | `eligible` | Straight-line geodesic proximity ≠ travel time | `2027-03-01` |
| `osm_road_corridors_v1` | OSM Contributors | `2026-12-06` | `2026-12-09` | Ghaziabad NCR | Periodic OSM snapshot | `eligible` | Road proximity only; no live congestion | `2027-03-01` |
| `crime_ghaziabad_historical_v1` | NCRB / UP Police SCRB | `2010-01-01` – `2022-12-31` | `2026-12-09` | Ghaziabad NCR | Annual official release (lagged) | `context_only` | District/metro aggregates only; never locality-attributed | Next NCRB release |
| `official_infra_register_v1` | NCRTC / DMRC / GDA / NHAI | `2009-01-01` – `2026-02-22` | `2026-12-09` | Ghaziabad NCR | Event-driven milestone updates | `conditional` | `INFRA-08`/`09` lack DPR GIS geometry; numeric score suppressed | `2027-03-01` |
| `infra_project_impact_sample_v1` | Project / CPCB | `2026-12-06` | `2026-12-09` | Ghaziabad NCR | Updated with `official_infra_register_v1` | `conditional` | Straight-line proxy associations only | `2027-03-01` |
| `nhb_residex_ghaziabad_v1` | National Housing Bank | `2018-04-01` – `2025-12-31` | `2026-12-09` | Ghaziabad (city) | Quarterly official release | `context_only` | City-level index only; not locality prices | Next NHB release |
| `rbi_hpi_delhi_v1` | Reserve Bank of India | `2010-04-01` – `2025-03-31` | `2026-12-09` | Delhi (city) | Quarterly official release | `context_only` | Regional Delhi benchmark only | Next RBI release |

---

## 2. Restricted / Non-Public Datasets (Excluded at API Boundary)

| Dataset Code | Source Organization | Observation Period | Publication Eligibility | Status |
|---|---|---|---|---|
| `99acres_asking_prices_v1` | Info Edge (99acres) | `2022-01-01` – `2026-11-30` | `gated_pending_licensing` | Confined to Track B internal research |
| `up_circle_rates_ghaziabad_v1` | IGRS UP / Ghaziabad NIC | `2024-09-11` – `2025-12-31` | `internal_only` | Excluded from public APIs |

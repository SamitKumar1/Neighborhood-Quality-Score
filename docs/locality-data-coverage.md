# Pilot Locality Data Coverage Matrix (Phase 2)

**Last Updated:** `2026-12-06`  
**Pilot Localities (V1):** Vasundhara, Vaishali, Indirapuram, Pratap Vihar, Mohan Nagar (Ghaziabad, NCR)  
**Scope:** Evidence-backed coverage status across all 9 indicators. No arbitrary weights, composite quality scores, or gap-filling assumptions are applied.

---

## 1. Allowed Coverage Statuses

- `Verified locality-level`
- `Verified with broader geographical resolution`
- `Verified through spatial calculation`
- `Partial coverage`
- `Unavailable`
- `Not yet investigated`

---

## 2. Final Locality Data Coverage Matrix

| Indicator | Vasundhara | Vaishali | Indirapuram | Pratap Vihar | Mohan Nagar |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **AQI** | `Verified through spatial calculation` — CPCB `Vasundhara` stn (`1.58 km`), 5-pollutant 24H (`2021–2026`, `99.7%` eligible). | `Verified through spatial calculation` — CPCB `Indirapuram` stn (`2.29 km`), shared SW cluster, 5-pollutant 24H (`2021–2026`). | `Verified through spatial calculation` — CPCB `Indirapuram` stn (`1.39 km`), approx. centroid, 5-pollutant 24H (`2021–2026`). | `Verified through spatial calculation` — CPCB `Indirapuram` stn (`5.06 km`), weak proximity (`>5 km`), 5-pollutant 24H. | `Verified through spatial calculation` — CPCB `Vasundhara` stn (`2.64 km`), **LOW-confidence** proxy & no in-corridor monitor. |
| **Crime** | `Verified with broader geographical resolution` — NCRB (`2014–2022`) & UP SCRB (`2010–2016`) district + metro (`2020–2022`) context only. | `Verified with broader geographical resolution` — District/metro context only; no locality crime attribution. | `Verified with broader geographical resolution` — District/metro context only; no locality crime attribution. | `Verified with broader geographical resolution` — District/metro context only; no locality crime attribution. | `Verified with broader geographical resolution` — District/metro context only; no locality crime attribution. |
| **Schools** | `Verified through spatial calculation` — OSM `186` edu facilities within `1–5 km` WGS84 geodesic buffers (`4 / 21 / 53`). | `Verified through spatial calculation` — OSM `186` edu facilities within `1–5 km` buffers (`2 / 31 / 158`). | `Verified through spatial calculation` — OSM `186` edu facilities within `1–5 km` buffers (`3 / 27 / 68`). | `Verified through spatial calculation` — OSM `186` edu facilities within `1–5 km` buffers (`1 / 8 / 34`). | `Verified through spatial calculation` — OSM `186` edu facilities (`2 / 15 / 38`), **LOW-confidence** metro-station proxy. |
| **Healthcare** | `Verified through spatial calculation` — OSM `274` healthcare facilities (`1–5 km`, separate categories; `1` hosp `<=1 km`). | `Verified through spatial calculation` — OSM `274` healthcare facilities (`1–5 km`, separate categories; `7` hosp `<=1 km`). | `Verified through spatial calculation` — OSM `274` healthcare facilities (`1–5 km`, separate categories; `5` hosp `<=1 km`). | `Verified through spatial calculation` — OSM `274` healthcare facilities (`1–5 km`, separate categories; `6` hosp `<=1 km`). | `Verified through spatial calculation` — OSM `274` healthcare facilities (`0` hosp `<=1 km`), **LOW-confidence** proxy. |
| **Green cover** | `Verified through spatial calculation` — Sentinel-2 `10 m` NDVI (`49.02% > 0.20`), WorldCover, `86` OSM parks (`1.5 km` buffer). | `Verified through spatial calculation` — Sentinel-2 `10 m` NDVI (`47.76% > 0.20`), WorldCover, `39` OSM parks (`1.5 km` buffer). | `Verified through spatial calculation` — Sentinel-2 `10 m` NDVI (`40.66% > 0.20`), WorldCover, `42` OSM parks (`1.5 km` buffer). | `Verified through spatial calculation` — Sentinel-2 `10 m` NDVI (`30.90% > 0.20`), WorldCover, `9` OSM parks (`1.5 km` buffer). | `Verified through spatial calculation` — Sentinel-2 `10 m` NDVI (`42.77% > 0.20`), `70` OSM parks (`1.5 km` buffer), **LOW-confidence** proxy. |
| **Water** | `Unavailable` — GNN/Jal Kal portals expose billing only; SLB is city-wide; deferred for V1. | `Unavailable` — No locality-level municipal supply reliability data; deferred for V1. | `Unavailable` — No locality-level municipal supply reliability data; deferred for V1. | `Unavailable` — No locality-level municipal supply reliability data; deferred for V1. | `Unavailable` — No locality-level municipal supply reliability data; deferred for V1. |
| **Power** | `Unavailable` — PVVNL planned-shutdown PDFs lack archives/unplanned outages; UPERC is DISCOM-wide; deferred for V1. | `Unavailable` — No locality/feeder reliability archive; deferred for V1. | `Unavailable` — No locality/feeder reliability archive; deferred for V1. | `Unavailable` — No locality/feeder reliability archive; deferred for V1. | `Unavailable` — No locality/feeder reliability archive; deferred for V1. |
| **Metro accessibility** | `Verified through spatial calculation` — WGS84 geodesic to OSM stations: `Shyam Park` (`1.772 km`), `Sahibabad` RRTS (`0.910 km`), `4` metro `<=3 km`. | `Verified through spatial calculation` — `Vaishali` (`0.552 km`), `Anand Vihar` RRTS (`1.750 km`), `7` metro `<=3 km`. | `Verified through spatial calculation` — `Noida Electronic City` (`1.499 km`), `Sahibabad` RRTS (`3.300 km`), `3` metro `<=3 km`. | `Verified through spatial calculation` — `Shaheed Sthal` (`2.955 km`), `Ghaziabad` RRTS (`3.138 km`), `1` metro `<=3 km`. | `Verified through spatial calculation` — `Mohan Nagar` (`0.000 km`* proxy), `Sahibabad` RRTS (`1.966 km`), **LOW-confidence** proxy. |
| **Historical property prices** | `Verified locality-level` — 99acres `40` rows (`20`Q `2022-Q1`–`2026-Q4`, Flat & Builder Floor; `2026-Q4` partial; asking price). | `Verified locality-level` — 99acres `40` rows (`20`Q `2022-Q1`–`2026-Q4`, Flat & Builder Floor; `2026-Q4` partial; asking price). | `Verified locality-level` — 99acres `40` rows (`20`Q `2022-Q1`–`2026-Q4`, Flat & Builder Floor; `2026-Q4` partial; asking price). | `Partial coverage` — 99acres `28` rows (`18` unique Qs: `17` Flat, `11` Builder Floor; `12` missing cells; `2026-Q4` partial). | `Partial coverage` — 99acres `19` rows (`17` unique Qs: `17` Flat, `2` Builder Floor; `21` missing cells; `2026-Q4` partial). |

---

## 3. Coverage Summary Counts (45 Locality × Indicator Cells)

| Coverage Status | Cell Count (of 45) | Indicators |
| :--- | ---: | :--- |
| `Verified locality-level` | `3` | Historical property prices (`Vasundhara`, `Vaishali`, `Indirapuram`) |
| `Partial coverage` | `2` | Historical property prices (`Pratap Vihar`, `Mohan Nagar`) |
| `Verified through spatial calculation` | `25` | AQI (`5`), Schools (`5`), Healthcare (`5`), Green cover (`5`), Metro accessibility (`5`) |
| `Verified with broader geographical resolution` | `5` | Crime (`5`) |
| `Unavailable` | `10` | Water (`5`), Power (`5`) |
| `Not yet investigated` | `0` | None |

---

## 4. Detailed Evidence by Indicator

### 1. AQI
- **Sources:** CPCB 24H historical exports (`2021-01-01` to `2026-11-30`, `9,722` station-days across `9` Ghaziabad stations) and `data.gov.in` real-time snapshot (`63` records, `54` unique).
- **Spatial Method & Limitations:** WGS84 geodesic assignment from locality reference points to monitoring stations (`no IDW/interpolation`). `Indirapuram` station serves both `Indirapuram` (`1.39 km`) and `Vaishali` (`2.29 km`) and is nearest to `Pratap Vihar` (`5.06 km`, weak coverage). `Vasundhara` station serves `Vasundhara` (`1.58 km`) and `Mohan Nagar` (`2.64 km`). Only the `5` 24-hour pollutants (`PM2.5`, `PM10`, `NO2`, `SO2`, `NH3`) are CPCB-compatible (`94.03%` eligible); `24H` `CO`/`Ozone` are 24-hour daily means rather than 8-hour rolling maximums and are excluded.
- **Files:** `backend/research/aqi/processed/historical_24h_consolidated.csv`, `backend/research/aqi/docs/aqi_methodology_verification.md`, `backend/research/aqi/docs/station_coverage.md`.

### 2. Crime
- **Sources:** NCRB District (`2014–2022`, `1,065` rows), UP SCRB District (`2010–2016`, `46` rows), NCRB Metropolitan City (`2020–2022`, `144` rows) = `1,255` rows; plus `ghaziabad_police_stations.csv` (`25` stations, no jurisdiction polygons).
- **Limitations:** No verified police-station-level crime counts or jurisdiction polygons exist. District/city figures are strictly broader-resolution context and are never divided among the 5 localities. July 2024 `IPC → BNS` transition affects longitudinal continuity; `2023–2024` NCRB district Excel tables were not located.
- **Files:** `backend/research/crime/data/processed/ghaziabad_crime_by_year.csv`, `backend/research/crime/docs/crime_final_audit.md`, `backend/research/crime/docs/decisions.md`.

### 3. Schools & 4. Healthcare
- **Sources:** OpenStreetMap Overpass API (`186` unique education: `158` school, `20` college, `6` kindergarten, `2` university; `274` unique healthcare: `134` hospital, `66` clinic, `32` pharmacy, `20` doctors, `9` centre, `8` dentist, `5` diagnostic_laboratory; `460` combined) + `752` non-geocoded Samagra Shiksha UP district records (`526` unique non-null 11-digit UDISE codes; `222` duplicated UDISE codes across `448` rows).
- **Spatial Method & Limitations:** Straight-line WGS84 geodesic distances within `1 km`, `3 km`, `5 km` buffers around `validated_localities.json` (not road travel time or capacity/quality). OSM ownership (`82.3%` edu / `94.9%` hc missing), education level (`93.5%` missing), and beds (`99.3%` missing) are sparse. `0` verified cross-source school matches. Mohan Nagar uses `LOW`-confidence metro-station proxy `node:6397652318`.
- **Files:** `backend/research/schools_healthcare/data/processed/facility_accessibility_sample.csv`, `backend/research/schools_healthcare/docs/final_data_audit.md`, `backend/research/schools_healthcare/docs/v1_decisions.md`.

### 5. Green Cover
- **Sources:** Copernicus Sentinel-2 L2A (`10 m`, `2017–2026`, sample `2026-11-29`), ESA WorldCover (`10 m`, `2020–2021`), USGS Landsat C2 L2 (`30 m`, `2013–2026`), and OpenStreetMap `leisure=park|garden` (`2026-12-05`).
- **Spatial Method & Limitations:** `1.5 km` circular buffers (`71,651` pixels per locality) in `EPSG:32643` around `validated_localities.json` (only Vasundhara has an OSM residential polygon). Total vegetation (`NDVI > 0.20`) is kept strictly separate from public parks (`OSM`).
- **Files:** `backend/research/green_cover/data/processed/green_cover_locality_summary.csv`, `backend/research/green_cover/docs/green_cover_feasibility_report.md`.

### 6. Water & 7. Power
- **Sources Investigated:** GNN/Jal Kal (`onlinegnn.com`, `jalkal.onlinegnn.com`), MoHUA SLB, India-WRIS; PVVNL (`pvvnl.org`), UPERC (`uperc.org`), Vidyut Pravah, NPP.
- **Limitations:** No digital, historical, locality-specific water supply-hour or power outage datasets exist publicly. Both indicators are formally **Deferred due to insufficient evidence** for V1.
- **Files:** `backend/research/water_power/docs/water_feasibility_report.md`, `backend/research/water_power/docs/power_feasibility_report.md`, `backend/research/water_power/data/processed/source_technical_audit.csv`.

### 8. Metro Accessibility
- **Sources:** Official NCRTC/DMRC/GDA/NHAI status & completion dates (`projects_register.csv`: `INFRA-01`–`INFRA-09`) combined with OSM Overpass `38` unique Metro/RRTS stations and major road corridors (`EPSG:4326`).
- **Spatial Method & Limitations:** Straight-line WGS84 geodesic distances from `validated_localities.json`. Operational/completed projects (`INFRA-01`–`INFRA-07`) are strictly separated from `Proposed` extensions (`INFRA-08`, `INFRA-09`), and `INFRA-04` (`2023-10-20`) / `INFRA-05` (`2026-02-22`) are gated by `actual_completion_date`. Mohan Nagar's `0.000 km` reflects its `LOW`-confidence metro-station proxy.
- **Files:** `backend/research/infrastructure/data/processed/locality_transit_accessibility.csv`, `backend/research/infrastructure/data/processed/project_locality_impact_sample.csv`, `backend/research/infrastructure/docs/infrastructure_feasibility_report.md`.

### 9. Historical Property Prices
- **Sources:** 99acres locality-level quarterly asking prices (`167` rows: `94` `Flat/Apartment`, `73` `Builder Floor`, `Super Built up Area`, `₹/sqft`, `2022-Q1`–`2026-Q4`), plus separate city-level benchmarks (`118` rows: NHB RESIDEX Ghaziabad `2018-Q2`–`2025-Q4`, RBI HPI Delhi `2010-Q2`–`2025-Q1`) and 3 scanned UP Circle Rate PDFs (OCR deferred; `circle_rate_series.csv` header-only).
- **Limitations:** Asking prices are seller quotes, not registered transactions; all `9` `2026-Q4` rows are partial (`Till Nov 2026`); `Pratap Vihar` (`12` missing cells) and `Mohan Nagar` (`21` missing cells, `Builder Floor` only `2022-Q1`–`Q2`) have `Partial coverage`.
- **Files:** `backend/research/real_estate_prices/data/processed/locality_price_sample.csv`, `backend/research/real_estate_prices/docs/price_data_final_audit.md`, `backend/research/real_estate_prices/docs/historical_price_data_availability.md`.

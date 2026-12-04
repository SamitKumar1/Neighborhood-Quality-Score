# Facility Source Report — Schools & Healthcare

## 1. Source Inventory & Access Status

| Source | Type | Download URL / Endpoint | Status | Retrieval Date | Coverage & Granularity | License / Reuse Terms |
|---|---|---|---|---|---|---|
| **OpenStreetMap (Overpass API)** | Crowd-sourced GIS | `https://overpass-api.de/api/interpreter` (fallbacks: `z.overpass-api.de`, `overpass.osm.ch`) | **Downloaded** | `2026-12-03` | `186` education + `274` healthcare geocoded facilities (`EPSG:4326`) within 5 km of 5 localities | **ODbL** (`© OpenStreetMap contributors`, `https://www.openstreetmap.org/copyright`) |
| **Samagra Shiksha UP** | Official State Education | `https://samagrashikshaup.in/Home/GetBlockName` & `GetSchoolName` | **Downloaded** (detail page 404s) | `2026-12-03` | `752` Ghaziabad District rows (`5` blocks; `526` unique non-null 11-digit UDISE codes); **no coordinates** | Government of UP public portal (reuse terms require verification) |
| **UDISE+ (KYS / GIS / Microdata)** | Official National Education | `https://kys.udiseplus.gov.in/`, `microdata.udiseplus.gov.in`, `schoolgis.udiseplus.gov.in` | **Gated / Aggregate only** | `2026-12-03` | Public region KPI (`2,713` schools in Ghaziabad); KYS search gated by **image CAPTCHA**; Microdata/API require **login**; GIS failed | Government of India (MoE) |
| **ABDM Health Facility Registry (NHPR)** | Official National Health | `https://facility.abdm.gov.in/` / `https://nhpr.abdm.gov.in/nhpr/v4/search/facility` | **Gated (CAPTCHA)** | `2026-12-03` | Public search gated by **image math CAPTCHA**; no bulk CSV/JSON export | National Health Authority (ABDM) |
| **MoHFW (*Health Dynamics of India 2024–25*)** | Official National Health | `https://www.mohfw-dohfw.gov.in/static/uploads/2026/10/ad371537b4765ba9d19b44c338e099d6.pdf` | **Downloaded** | `2026-12-03` | **District-aggregated counts only** (Ghaziabad: `150+84` SC, `16+53` PHC, `5` CHC, `3` DH); no facility-level data | Government of India (MoHFW) |
| **ABDM UP Dashboard** | Official State Health | `https://abdmup.uphealthfacility.in/` | **Investigated (Aggregate only)** | `2026-12-03` | Ghaziabad KPI (`2,500` Verified HFR); no facility coordinates | Government of UP |
| **Ghaziabad District Portal** | Official District | `https://ghaziabad.nic.in/en/public-utility-category/hospitals/` & `2025052341.pdf` | **Downloaded** | `2026-12-03` | `2` District Hospitals (HTML) + Ayushman Bharat empanelled list (PDF); no bulk geocoded CSV | District Administration Ghaziabad |
| **NHP / UP DGMH** | Official Health | `https://www.nhp.gov.in/`, `https://dgmhup.gov.in/` | **Inaccessible** | `2026-12-03` | Connection timeout / empty response | N/A |

## 2. Data Layer Separation
- **Raw (`data/raw/`):** Untouched Overpass JSONs, Samagra Shiksha JSON, MoHFW PDF, and District HTML/PDF.
- **Interim (`data/interim/extracted/`):** Unverified cross-source name-similarity candidates (`school_cross_source_candidates.csv`).
- **Processed (`data/processed/`):** Deduplicated `EPSG:4326` CSVs/GeoJSONs, preliminary geodesic proximity table (`facility_accessibility_sample.csv`), and machine-readable audit outputs (`data/processed/audit/`).

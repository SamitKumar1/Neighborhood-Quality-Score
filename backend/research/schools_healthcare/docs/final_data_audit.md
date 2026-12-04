# Final Technical & Data-Quality Audit — Task 2.4 (Schools & Healthcare Accessibility)

**Audit Date:** 2026-12-04  
**Scope:** Independent verification of the Task 2.4 Schools and Healthcare Accessibility research package (`backend/research/schools_healthcare/`), without modifying raw datasets or implementing scoring.

---

## 1. Audit Scope & Files Inspected

Inspected all raw, interim, processed, script, and documentation artifacts under `backend/research/schools_healthcare/` and `backend/research/aqi/processed/validated_localities.json`:
- **Raw:** `data/raw/osm/education/*_5km.json`, `data/raw/osm/healthcare/*_5km.json`, `data/raw/up_education/samagra_shiksha_ghaziabad_schools.json`, `data/raw/up_health/ghaziabad_nic_hospitals.html`, `data/raw/up_health/ghaziabad_ayushman_hospitals_2025.pdf`, `data/raw/other_sources/mohfw_health_dynamics_2024_25.pdf`
- **Interim:** `data/interim/extracted/school_cross_source_candidates.csv`
- **Processed:** `schools.csv`, `schools.geojson`, `healthcare_facilities.csv`, `healthcare_facilities.geojson`, `facilities_combined.geojson`, `facility_accessibility_sample.csv`, `data_quality_report.csv`
- **Scripts:** `scripts/fetch_osm_facilities.py`, `scripts/process_facilities.py`, and new reproducible audit script `scripts/run_final_facility_audit.py`
- **Canonical localities:** `backend/research/aqi/processed/validated_localities.json`

---

## 2. Verification Results Summary

| Verification Check | Status | Key Evidence |
|---|---|---|
| **Check 1 — Samagra Shiksha UP Coverage & UDISE** | **PASS WITH CAVEAT** | `752` district-wide records (`5` blocks, non-geocoded); `748` valid 11-digit UDISE codes (`4` missing/non-numeric); `527` unique UDISE values (`222` UDISE codes duplicated across `448` rows between Bhojpur and Nagar Ghaziabad) |
| **Check 2a — OSM Education Integrity** | **PASS** | `186` unique OSM objects (`0` duplicates across `schools.csv`, `schools.geojson`, `facilities_combined.geojson`); `0` invalid/out-of-bounds coords; `82.3%` missing ownership, `93.5%` missing level |
| **Check 2b — OSM Healthcare Integrity** | **PASS** | `274` unique OSM objects (`0` duplicates across `healthcare_facilities.csv`, `healthcare_facilities.geojson`, `facilities_combined.geojson`); `0` invalid/out-of-bounds coords; `94.9%` missing ownership, `99.3%` missing beds |
| **Check 3 — Cross-Source School Candidates** | **PASS WITH CAVEAT** | `2` substring candidates in `school_cross_source_candidates.csv`; **both are false positives** (`SARA` matched `Saraswati Shisu Mandir Ground`, `SHYAM PARK` matched `Sarvodaya Bal Vidyala Radhaya Shyam Park`); `0` auto-merged |
| **Check 4 — Mohan Nagar & Locality References** | **PASS WITH CAVEAT** | Mohan Nagar uses `node:6397652318` (GT Road / Metro station proxy, tagged Rajendra Nagar) with **LOW** confidence; Indirapuram uses `way:113685210` (Windsor Park neighbourhood) with **MEDIUM** confidence; no official boundary polygons |
| **Check 5 — Accessibility Recalculation** | **PASS WITH CAVEAT** | Independent `geopy.distance.geodesic` recomputation matches all `60` rows in `facility_accessibility_sample.csv` on `facility_count` (`0` diffs) and `nearest_distance_km` (`max_diff = 0.0000 km`); `3` minor `nearest_facility_name` `NaN` vs `osm_node_3813078061` fallback diffs at Indirapuram hospital |
| **Check 6 — Licensing & Attribution** | **PASS** | OSM ODbL (`© OpenStreetMap contributors`, `https://www.openstreetmap.org/copyright`), Samagra Shiksha UP, MoHFW, and District portals attributed separately; raw/processed/derived separated |

---

## 3. Detailed Audit Findings

### Check 1 — Samagra Shiksha UP School Coverage (`PASS WITH CAVEAT`)
- **Geographic scope:** Covers the **entire Ghaziabad district** (`5` blocks: `Bhojpur` `223`, `Nagar Ghaziabad` `223`, `Muradnagar` `120`, `Loni` `103`, `Rajapur` `83`) — **not** restricted to the 5 pilot localities. Non-geocoded (no latitude/longitude).
- **UDISE validation (`school_udise_audit.csv`):**
  - Total records: `752`
  - Valid 11-digit numeric UDISE codes: `748`
  - Invalid / missing UDISE codes: `4` (`udise_code` is `null` in JSON: `MMH BALIKA H.S.[]` twice, `MUSTFABAD[090901052s9]`, `PURVI JAWAHAR NAGAR[090901052t1]`)
  - Unique UDISE values: `527` (`526` non-null + `1` null group)
  - Duplicate UDISE rows: **`448` rows** spanning **`222` distinct UDISE codes**, predominantly duplicated between `Bhojpur` and `Nagar Ghaziabad` in the upstream Samagra Shiksha UP portal response.
  - Missing `school_name`: `0`
- **Retrieval:** Retrieved during Task 2.4 (`2026-12-03` / `2026-12-04`); detail endpoint (`Home/SchoolDetailsAndTeacher`) fails with 404 JS assets upstream, so reporting period and coordinates are **NOT VERIFIABLE** from this source.

### Check 2 — OSM Education & Healthcare Data Integrity (`PASS`)
- **Uniqueness (`osm_duplicate_audit.csv`):**
  - `schools.csv` & `schools.geojson`: `186` rows, `186` unique `source_id`, `0` duplicates (`358` raw Overpass elements minus `172` cross-buffer duplicates).
  - `healthcare_facilities.csv` & `healthcare_facilities.geojson`: `274` rows, `274` unique `source_id`, `0` duplicates (`568` raw Overpass elements minus `294` cross-buffer duplicates).
  - `facilities_combined.geojson`: `460` features (`186 + 274`), `460` unique `source_id`, `0` duplicates.
- **Coordinate validity (`coordinate_audit.csv`):** `0` invalid WGS84 coordinates and `0` points outside the plausible Ghaziabad/NCR bounding box (`28.45–28.90°N`, `77.15–77.65°E`).
- **Education attribute coverage:** `school` (`158`), `college` (`20`), `kindergarten` (`6`), `university` (`2`); missing `facility_name`: `39 / 186` (`21.0%`); missing `ownership`: `153 / 186` (`82.3%`); missing `education_level`: `174 / 186` (`93.5%`).
- **Healthcare attribute coverage:** `hospital` (`134`), `clinic` (`66`), `pharmacy` (`32`), `doctors` (`20`), `centre` (`9`), `dentist` (`8`), `diagnostic_laboratory` (`5`); missing `facility_name`: `14 / 274` (`5.1%`); missing `ownership`: `260 / 274` (`94.9%`); missing `capacity` (`beds` / `healthcare:capacity`): `272 / 274` (`99.3%`).

### Check 3 — School Cross-Source Candidates (`PASS WITH CAVEAT`)
- Inspected `data/interim/extracted/school_cross_source_candidates.csv` (`2` rows):
  1. `osm_way_955965830` (`Saraswati Shisu Mandir Ground`) $\leftrightarrow$ Samagra `SARA` (`09090401202`, `Nagar Ghaziabad`) — **Low-confidence / False positive** (matched via substring `"sara"`).
  2. `osm_way_1531893998` (`Sarvodaya Bal Vidyala Radhaya Shyam Park`) $\leftrightarrow$ Samagra `SHYAM PARK` (`09090900603`, `Nagar Ghaziabad`) — **Low-confidence / False positive** (matched via substring `"shyam park"`).
- **Verified matches:** `0`. Neither candidate was merged into `schools.csv`. Both inventories remain strictly separate.

### Check 4 — Mohan Nagar & Locality Reference Points (`PASS WITH CAVEAT`)
- All 5 localities in `validated_localities.json` match `facility_accessibility_sample.csv` and `geospatial_methodology.md`:
  - **Vasundhara (`28.6628814, 77.3757245`):** High confidence (`way:513482517`, `residential`).
  - **Vaishali (`28.6471629, 77.3346949`):** Medium confidence (`node:10811714127`, `suburb`).
  - **Indirapuram (`28.6380466, 77.3644168`):** Medium confidence (`way:113685210`, `neighbourhood` Windsor Park; no top-level OSM suburb node).
  - **Pratap Vihar (`28.6444638, 77.4097432`):** Medium confidence (`node:4009531294`, `locality`).
  - **Mohan Nagar (`28.6785372, 77.3840026`):** **LOW confidence** (`node:6397652318`, `railway=station` on GT Road under Rajendra Nagar). Preserved as a provisional proxy; all Mohan Nagar proximity counts inherit this uncertainty until an official boundary or verified centroid is obtained.

### Check 5 — Accessibility Calculation Audit (`PASS WITH CAVEAT`)
- Independent recalculation (`accessibility_recalculation.csv`) using `geopy.distance.geodesic` (WGS84) across `school`, `hospital`, `clinic` (`clinic + doctors + centre`), and `pharmacy` (plus separate `clinic_only` and `doctors_only` audits):
  - **Counts (`1`, `3`, `5 km` inclusive `<=`):** `60 / 60` rows match `facility_accessibility_sample.csv` (`count_diff = 0`).
  - **Nearest distances:** `60 / 60` rows match (`max_nearest_km_diff = 0.0000 km`).
  - **Minor bug discovered (`accessibility_discrepancies.csv`, `3` rows):** At Indirapuram `hospital` (`0.391 km`), `facility_accessibility_sample.csv` recorded `nearest_facility_name = NaN` instead of `osm_node_3813078061` because `r["facility_name"] or r["facility_id"]` in `process_facilities.py` treats `float("nan")` as truthy.

---

## 4. Issues Discovered & Final Audit Status

1. **Samagra Shiksha UP upstream duplicates:** `222` UDISE codes (`448` rows) are duplicated across `Bhojpur` and `Nagar Ghaziabad`, plus `4` invalid/null UDISE codes.
2. **Cross-source name matching:** Substring matching in `process_facilities.py` produced `2` false-positive candidates (`0` verified matches).
3. **Mohan Nagar reference point:** Remains a `LOW`-confidence metro-station proxy.
4. **`NaN` fallback bug:** `process_facilities.py` line 225 leaves `nearest_facility_name` as `NaN` when an OSM hospital lacks a `name` tag (`Indirapuram` nearest hospital `osm_node_3813078061`).
5. **Official portal gaps:** UDISE+ KYS and ABDM HFR facility searches are CAPTCHA-gated; MoHFW and ABDM UP provide district aggregates only.

**Final Audit Status:** **PASS WITH CAVEATS — Ready for V1 indicator integration** under the documented [V1 Decisions](v1_decisions.md), provided accessibility metrics are strictly presented as **preliminary straight-line geodesic proximity** (not facility quality, capacity, or road travel time).

# Data Quality Report — Schools & Healthcare Facilities

Summary metrics are saved in [data_quality_report.csv](../data/processed/data_quality_report.csv) and machine-readable audit outputs in `data/processed/audit/`.

## 1. Education (`schools.csv` — `186` unique OSM facilities)
- **Raw elements across 5 km buffers:** `358` (`172` cross-buffer duplicates removed by `(osm_type, osm_id)`).
- **Unique OSM objects:** `186` (`0` duplicates in `schools.csv`, `schools.geojson`, or `facilities_combined.geojson`).
- **Coordinate validity:** `0` invalid WGS84 coordinates; `0` outside plausible Ghaziabad/NCR bounds (`28.45–28.90°N`, `77.15–77.65°E`).
- **Facility types:** `school` (`158`), `college` (`20`), `kindergarten` (`6`), `university` (`2`).
- **Missing names:** `39 / 186` (`21.0%`) lack a `name` tag in OSM.
- **Missing ownership (`operator:type`):** `153 / 186` (`82.3%`) lack `operator:type`; government vs. private status is never inferred from names.
- **Missing education level (`grades`/`education`/`isced:level`):** `174 / 186` (`93.5%`) lack grade/level tags.
- **Tagging noise:** Some coaching centers (e.g., `M.S. Tutorial`) or universities (`Santhosh Deemed To Be Uniersity`) are tagged `amenity=school` in OSM.

## 2. Healthcare (`healthcare_facilities.csv` — `274` unique OSM facilities)
- **Raw elements across 5 km buffers:** `568` (`294` cross-buffer duplicates removed by `(osm_type, osm_id)`).
- **Unique OSM objects:** `274` (`0` duplicates in `healthcare_facilities.csv`, `healthcare_facilities.geojson`, or `facilities_combined.geojson`).
- **Coordinate validity:** `0` invalid WGS84 coordinates; `0` outside plausible Ghaziabad/NCR bounds.
- **Facility types:** `hospital` (`134`), `clinic` (`66`), `pharmacy` (`32`), `doctors` (`20`), `centre` (`9`), `dentist` (`8`), `diagnostic_laboratory` (`5`).
- **Missing names:** `14 / 274` (`5.1%`) lack a `name` tag (including the nearest OSM hospital to Indirapuram, `osm_node_3813078061` at `0.391 km`).
- **Missing ownership (`operator:type`):** `260 / 274` (`94.9%`).
- **Missing capacity (`beds`/`healthcare:capacity`):** `272 / 274` (`99.3%`) — only `2` facilities in OSM record bed capacity.

## 3. Samagra Shiksha UP (`samagra_shiksha_ghaziabad_schools.json` — `752` records)
- **Geographic scope:** Covers the **entire Ghaziabad district** across `5` blocks (`Bhojpur`: `223`, `Nagar Ghaziabad`: `223`, `Muradnagar`: `120`, `Loni`: `103`, `Rajapur`: `83`), not just the 5 pilot localities. Non-geocoded (no coordinates).
- **UDISE validation:** `748 / 752` have valid 11-digit numeric UDISE codes; `4` have `null` `udise_code` (`MMH BALIKA H.S.[]` twice, `MUSTFABAD[090901052s9]`, `PURVI JAWAHAR NAGAR[090901052t1]`).
- **Duplicate UDISE codes (Audit finding):** `527` distinct `udise_str` values (`526` non-null + `1` null group); **`222` UDISE codes appear more than once across `448` rows** (primarily duplicated between `Bhojpur` and `Nagar Ghaziabad` in the upstream portal).
- **Missing school names:** `0 / 752`.
- **Cross-source matching:** `2` substring candidates in `school_cross_source_candidates.csv` (`SARA`, `SHYAM PARK`) are both false positives; `0` verified matches.

## 4. Accessibility Sample Audit (`facility_accessibility_sample.csv`)
- Independent `geopy.distance.geodesic` recalculation matched `60 / 60` rows on `facility_count` (`0` diffs) and `nearest_distance_km` (`max_diff = 0.0000 km`).
- **Minor bug noted:** `process_facilities.py` line 225 (`r["facility_name"] or r["facility_id"]`) left `nearest_facility_name` as `NaN` instead of `osm_node_3813078061` for Indirapuram's nearest hospital (`3` rows in `accessibility_discrepancies.csv`).

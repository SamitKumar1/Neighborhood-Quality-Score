# Phase 3, Task 3.5 — Independent Phase 2 Reproduction & Validation Report

**Date:** 2026-12-09  
**Method:** PostGIS `ST_Distance(::geography)` outputs compared against Phase 2 `geopy.distance.geodesic` benchmark CSVs (`aqi_locality_coverage.csv`, `locality_transit_accessibility.csv`, `facility_accessibility_sample.csv`).

---

## 1. AQI Station Distance Reproduction (`0.0000 km` Diff)

| Locality | Phase 2 (`aqi_locality_coverage.csv`) | Phase 3 PostGIS | Diff | Coverage Status |
|---|---:|---:|---:|---|
| **Vasundhara** | `1.827 km` | `1.827 km` | `0.0000 km` | Reasonable coverage |
| **Vaishali** | `2.288 km` | `2.288 km` | `0.0000 km` | Limited coverage |
| **Indirapuram** | `1.099 km` | `1.099 km` | `0.0000 km` | Reasonable coverage |
| **Pratap Vihar** | `5.055 km` | `5.055 km` | `0.0000 km` | **Poor coverage (>5 km gap)** |
| **Mohan Nagar** | `3.302 km` | `3.302 km` | `0.0000 km` | Poor coverage (**Low** coord proxy) |

### Vasundhara `1.58 km` vs `1.827 km` Discrepancy Explained
- `1.58 km` in `station_coverage.md` (and `docs/locality-data-coverage.md`) was computed from an earlier exploratory coordinate (`node:10811272468`, `28.6619725, 77.3732972`).
- `1.827 km` is the **authoritative** distance computed from canonical `validated_localities.json` (`way:513482517`, `28.6628814, 77.3757245`) to Vasundhara CPCB station (`28.6603346, 77.3572563`).

---

## 2. Operational Transit Reproduction (`0.0000 km` Diff)

- All 5 localities match `locality_transit_accessibility.csv` with **`0.0000 km` diff** on nearest Metro & RRTS distances and **100% exact match** on `metro_within_3km` (`4, 7, 3, 1, 5`).
- `INFRA-08` and `INFRA-09` (`proposed`) are strictly excluded.

---

## 3. Facility Accessibility Reproduction (`60/60` Rows Accounted)

- **Hospitals (`15/15` rows):** `0` diffs.
- **Pharmacies (`15/15` rows):** `0` diffs.
- **Clinic Cluster (`clinic + doctors + centre`, `15/15` rows):** `0` diffs when summed; kept strictly separate per category in Task 3.5.
- **Education (`15/15` rows):** Phase 2 `facility_accessibility_sample.csv` counted all `education_facilities` (`school + college + kindergarten + university`) under `school` (e.g., `Vasundhara 1 km = 4`). Task 3.5 preserves the canonical category distinction (`3` schools + `1` college `Mewar Institute of Management` at `0.631 km` = `4`), accounting for 100% of every difference.

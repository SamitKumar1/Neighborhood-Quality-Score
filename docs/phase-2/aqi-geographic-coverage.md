# AQI Station-to-Locality Geographic Coverage Assessment

**Project:** Neighbourhood Quality Score for NCR Homebuyers  
**Phase:** Phase 2 – Data Source Research and Collection Strategy  
**Indicator:** Air Quality (AQI)  
**Responsible developer:** Developer 2  
**Last updated:** 2 December 2026  

---

## 1. Objective

Determine whether the nine Ghaziabad AQI monitoring stations identified from `data.gov.in` provide sufficient geographical coverage to support provisional locality-level air-quality analysis for the five pilot localities:

1. Vasundhara
2. Vaishali
3. Indirapuram
4. Pratap Vihar
5. Mohan Nagar

---

## 2. Coordinate Validation Method

Candidate coordinates in `backend/research/aqi/processed/locality_candidates.json` were audited against OpenStreetMap (OSM) Nominatim metadata and live Nominatim lookups (`Indirapuram, Ghaziabad` and `Mohan Nagar, Ghaziabad`). Rejected candidates were preserved in validation notes (`backend/research/aqi/processed/validated_localities.json`) rather than silently discarded.

| Pilot locality | Validated Lat, Lon | Source | Confidence | Validation & rejected-candidate notes |
|---|---:|---|---|---|
| Vasundhara | 28.6628814, 77.3757245 | OSM `way 513482517` (`type=residential`) | High | Selected Candidate 2 (residential `way` with bounding box `28.6488052–28.6721610, 77.3505111–77.3993228`). Candidate 1 (`suburb` node `28.6619725, 77.3732972`) is ~0.26 km away and consistent. |
| Vaishali | 28.6471629, 77.3346949 | OSM `node 10811714127` (`type=suburb`) | Medium | Selected Candidate 2 (`suburb` node). Rejected Candidate 1 (`node 10314380322`, `28.6496701, 77.339575`) because it represents Vaishali Metro/railway station on Madan Mohan Malviya Marg. Point-only (no polygon boundary). |
| Indirapuram | 28.6380466, 77.3644168 | OSM `way 113685210` (`type=neighbourhood`, Windsor Park) | Medium | No top-level `suburb` or `locality` node/boundary exists for Indirapuram in OSM Nominatim. Retained Candidate 1 (`Windsor Park, Indirapuram`) as a central residential proxy. Rejected Candidate 2 (`Indirapuram Habitat Center` mall), Candidate 3 (`DPS Indirapuram` school, located in Vasundhara), and out-of-locality police/school hits. |
| Pratap Vihar | 28.6444638, 77.4097432 | OSM `node 4009531294` (`type=locality`) | Medium | Retained Candidate 1 (`locality` node); point-only representation with no official boundary polygon. |
| Mohan Nagar | 28.6785372, 77.3840026 | OSM `node 6397652318` (`type=station`) | Low | No separate `suburb`/`locality` node exists for Mohan Nagar in OSM. Candidate 1 points to Mohan Nagar Metro/railway station on GT Road (tagged under suburb `Rajendra Nagar`) and is retained only as a provisional junction proxy. |

---

## 3. Distance-Calculation Method

- **Method:** Straight-line WGS-84 geodesic distance in kilometres (`geopy.distance.geodesic`), implemented in `backend/research/aqi/calculate_station_locality_distances.py`.
- **Scope:** Complete `9 stations × 5 localities = 45` pairs saved in `backend/research/aqi/processed/aqi_station_locality_distances.csv`.
- **Exclusions:** No road distance or travel time was calculated; no universal acceptable distance threshold was invented or applied.

---

## 4. Nearest-Station Summary Results

| Locality | Nearest Station | Nearest Distance (km) | Second-Nearest Station | Second-Nearest Distance (km) | Coordinate Confidence |
|---|---|---:|---|---:|---|
| Vasundhara | Vasundhara | 1.827 | Indirapuram | 2.526 | High |
| Vaishali | Indirapuram | 2.288 | Vasundhara | 2.645 | Medium |
| Indirapuram | Indirapuram | 1.099 | Vasundhara | 2.567 | Medium |
| Pratap Vihar | Indirapuram | 5.055 | Vasundhara | 5.424 | Medium |
| Mohan Nagar | Vasundhara | 3.302 | Indirapuram | 4.387 | Low |

*(All distances are measured from the validated representative coordinate—or OSM residential centroid for Vasundhara—not from an entire municipal boundary.)*

---

## 5. Geographic Coverage Assessment by Locality

### 5.1 Vasundhara — `Reasonable coverage`
- **Station proximity:** `Vasundhara` (`1.827 km`), `Indirapuram` (`2.526 km`). The `Vasundhara` station (`28.6603346, 77.3572563`) lies inside the OSM residential bounding box (`28.6488052–28.6721610, 77.3505111–77.3993228`).
- **Assessment & limitations:** Having a named station inside Vasundhara plus a second nearby station provides adequate provisional coverage. However, measurements are point-based at the station and cannot capture micro-scale differences near Link Road, Hindon corridors, or localized construction across all sectors.

### 5.2 Indirapuram — `Reasonable coverage`
- **Station proximity:** `Indirapuram` (`1.099 km`), `Vasundhara` (`2.567 km`).
- **Assessment & limitations:** Both stations are close to central Indirapuram, and the `Indirapuram` station is named for the township. However, OSM lacks a township-wide boundary/suburb node, so distances are measured from `Windsor Park` (`Medium` confidence) rather than the full locality extent. Pockets bordering NH-9/DME or dense commercial corridors may experience higher localized pollution than interior residential sectors.

### 5.3 Vaishali — `Limited coverage`
- **Station proximity:** `Indirapuram` (`2.288 km`), `Vasundhara` (`2.645 km`).
- **Assessment & limitations:** Vaishali has no dedicated monitoring station inside the locality, so any proxy relies on stations in adjacent Indirapuram and Vasundhara. Distance is measured from a point-only `suburb` node (`Medium` confidence), and Vaishali's proximity to the Delhi border (Anand Vihar / Kaushambi transit hubs and Link Road) introduces traffic-related uncertainty not directly observed by those stations.

### 5.4 Pratap Vihar — `Poor coverage`
- **Station proximity:** `Indirapuram` (`5.055 km`), `Vasundhara` (`5.424 km`). All nine Ghaziabad stations are more than 5 km away.
- **Assessment & limitations:** Distance is measured from a single `locality` point node (`Medium` confidence) without an official boundary. Over 5 km of separation—along with intervening corridors such as the Hindon River and NH-9—makes adjacent residential stations a weak proxy for local air quality in Pratap Vihar.

### 5.5 Mohan Nagar — `Poor coverage`
- **Station proximity:** `Vasundhara` (`3.302 km`), `Indirapuram` (`4.387 km`).
- **Assessment & limitations:** Two separate gaps weaken coverage: (1) **Coordinate uncertainty (`Low` confidence)**—OSM returned only the Mohan Nagar railway/metro station node on GT Road (tagged under Rajendra Nagar), not a locality centroid or boundary; and (2) **Land-use mismatch**—Mohan Nagar is a major arterial/industrial-commercial junction (GT Road / Link Road / nearby Sahibabad industrial corridor), whereas the closest stations (`Vasundhara` and `Indirapuram`) sit in residential sectors over 3.3 km away.

---

## 6. Overall Limitations & Project Constraints

- **Station vs. locality distinction:** Monitoring-station readings are point observations and must **not** be treated as direct measurements of an entire locality.
- **No official municipal boundaries:** Except for Vasundhara's OSM residential bounding box, analyses rely on representative point coordinates; distances reflect point-to-station proximity only.
- **No finalized thresholds or weights:** Preliminary classifications (`Reasonable`, `Limited`, `Poor`) are research judgements based on proximity, station siting, and land-use context—not finalized scoring weights, formulas, or universal distance cutoffs.

---

## 7. Recommendations

1. **Vaishali (`Limited coverage`):** Flag proxy uncertainty in the Phase 2 data-quality framework; evaluate whether nearby Delhi (Anand Vihar) CPCB stations should be checked in future phases if cross-border coverage is permitted.
2. **Pratap Vihar & Mohan Nagar (`Poor coverage`):** Do not force a direct one-to-one station proxy without explicit uncertainty flags in the UI/model. Obtain verified municipal/ward boundaries for all five localities (especially Indirapuram and Mohan Nagar) before finalizing any Phase 3 spatial interpolation or proxy design.
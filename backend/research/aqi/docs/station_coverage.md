# Station-to-Locality Geographic Coverage (V1)

**Status:** Verified (Geographic Investigation Complete — Scoring & Association Not Yet Implemented)  
**Scope:** Spatial proximity and coverage assessment connecting the 5 V1 pilot localities in Ghaziabad, NCR to the 9 CPCB continuous ambient air quality monitoring stations.

---

## 1. Pilot Localities

1. **Vasundhara**
2. **Vaishali**
3. **Indirapuram**
4. **Pratap Vihar**
5. **Mohan Nagar**

Each locality is treated as a single geographic unit in V1 (no sub-locality grid cells).

---

## 2. Verified CPCB Station Coordinates

Verified directly against `research/aqi/processed/aqi_final_sample.csv` (sourced from `data.gov.in` CPCB real-time feed):

| Station | Full CPCB Station Name | Latitude | Longitude | Historical Span |
| :--- | :--- | ---: | ---: | :--- |
| **Dasna Dehat** | `Dasna Dehat, Ghaziabad-UPPCB` | `28.684514` | `77.536291` | `2026` only (`19` days) |
| **Govindpuram** | `Govindpuram, Ghaziabad - UPPCB` | `28.694528` | `77.494705` | `2026` only (`334` days, sparse) |
| **Indirapuram** | `Indirapuram, Ghaziabad - UPPCB` | `28.646233` | `77.358075` | `2021`–`2026` (Core) |
| **Loni** | `Loni, Ghaziabad - UPPCB` | `28.757294` | `77.278792` | `2021`–`2026` (Core) |
| **New Tehsil-Loni** | `New Tehsil-Loni, Ghaziabad-UPPCB` | `28.737621` | `77.311662` | `2026` only (`61` days, sparse) |
| **Sanjay Nagar** | `Sanjay Nagar, Ghaziabad - UPPCB` | `28.685382` | `77.453839` | `2021`–`2026` (Core) |
| **Vasundhara** | `Vasundhara, Ghaziabad - UPPCB` | `28.6603346` | `77.3572563` | `2021`–`2026` (Core) |
| **Ved Vihar-Loni** | `Ved Vihar-Loni, Ghaziabad - UPPCB` | `28.739153` | `77.273668` | `2026` only (`334` days, sparse) |
| **Wave City** | `Wave City, Ghaziabad - UPPCB` | `28.646675` | `77.489049` | `2026` only (`334` days, sparse) |

---

## 3. Locality Reference Coordinates & Provenance

> **Important distinction:** None of the coordinates below represent an official municipal ward polygon from Ghaziabad Nagar Nigam. Each is a point reference (either an OpenStreetMap `place` node or a secondary geospatial centroid) used strictly for V1 distance approximation.

| Locality | Selected Reference (`lat, lon`) | Source & OSM / Geospatial Type | Selection Rationale & Rejected Candidates |
| :--- | :--- | :--- | :--- |
| **Vasundhara** | `28.6619725, 77.3732972` | OSM Nominatim `place=suburb` (`node:10811272468`) | Selected over Candidate 2 (`way:513482517`, `landuse=residential` at `28.6628814, 77.3757245`, `0.26 km` away) as the canonical OSM `place=suburb` point. |
| **Vaishali** | `28.6471629, 77.3346949` | OSM Nominatim `place=suburb` (`node:10811714127`) | Selected over Candidate 1 (`node:10314380322`, `railway=station` — Vaishali Metro Station at `28.6496701, 77.339575`) to avoid using a transit POI. |
| **Indirapuram** | `28.6410, 77.3710` | Secondary web geospatial centroid (`findlatitudeandlongitude.com`) | **Rejected all 3 Nominatim results** (`Windsor Park` residential society, `Indirapuram Habitat Center` mall, `DPS Indirapuram` school) because OSM lacks a `place=suburb` node for Indirapuram. The `28.6410, 77.3710` point lies centrally across Indirapuram's Khands (near Vaibhav/Ahinsa Khand `28.637–28.639, 77.361`), but remains an **approximate centroid** pending municipal ward verification. |
| **Pratap Vihar** | `28.6444638, 77.4097432` | OSM Nominatim `place=locality` (`node:4009531294`) | Only Nominatim candidate; represents an OSM `place=locality` point rather than a POI. |
| **Mohan Nagar** | `28.6790, 77.3740` | Secondary web geospatial centroid (`findlatitudeandlongitude.com`) | **Rejected Nominatim's sole result** (`node:6397652318`, `railway=station` — Mohan Nagar Metro Station at `28.6785372, 77.3840026`, `0.98 km` east) because it is a transit POI. Used approximate geospatial reference `28.6790, 77.3740` pending municipal boundary verification. |

---

## 4. Full Geodesic Distance Matrix (km)

Calculated using WGS-84 ellipsoidal geodesic distance (`geopy.distance.geodesic`) from each locality reference point to all 9 CPCB stations (rounded to 2 decimal places):

| Station | Vasundhara | Vaishali | Indirapuram | Pratap Vihar | Mohan Nagar |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **Indirapuram** *(Core)* | `2.29` | **`2.29`** | **`1.39`** | **`5.06`** | `3.95` |
| **Vasundhara** *(Core)* | **`1.58`** | `2.64` | `2.53` | `5.42` | **`2.64`** |
| **Sanjay Nagar** *(Core)* | `8.29` | `12.39` | `9.47` | `6.26` | `7.84` |
| **New Tehsil-Loni** *(2026)* | `10.32` | `10.28` | `12.18` | `14.09` | `8.91` |
| **Wave City** *(2026)* | `11.44` | `15.09` | `11.56` | `7.76` | `11.80` |
| **Govindpuram** *(2026)* | `12.40` | `16.50` | `13.47` | `9.99` | `11.92` |
| **Ved Vihar-Loni** *(2026)* | `12.96` | `11.81` | `14.45` | `16.94` | `11.86` |
| **Loni** *(Core)* | `14.03` | `13.37` | `15.73` | `17.89` | `12.72` |
| **Dasna Dehat** *(2026)* | `16.13` | `20.14` | `16.86` | `13.14` | `15.87` |

---

## 5. Geographic Coverage Assessment & Project-Level Distance Bands

### Project-Level Distance Bands *(Project Assumptions — Not Official CPCB Standards)*
- **Good proximity (`<= 3.0 km`) + verified `place` reference + multi-year core station:** `Good candidate coverage`
- **Close/moderate proximity (`<= 5.0 km`) with approximate centroid or no in-locality monitor:** `Moderate candidate coverage`
- **All stations `> 5.0 km` away:** `Weak candidate coverage`
- **No usable reference coordinate or no nearby station:** `Insufficient geographic evidence`

### Spatial Clustering Observation
The 9 CPCB stations are **unevenly clustered** across Ghaziabad:
1. **South-west cluster (`2` core stations):** `Vasundhara` and `Indirapuram` sit `1.56 km` apart on the western side of Ghaziabad, serving all 5 pilot localities as their 1st and 2nd nearest stations.
2. **North-west Loni cluster (`3` stations):** `Loni`, `New Tehsil-Loni`, `Ved Vihar-Loni` (`8.9–17.9 km` away from pilot localities).
3. **Central/East cluster (`4` stations):** `Sanjay Nagar`, `Wave City`, `Govindpuram`, `Dasna Dehat` (`6.3–20.1 km` away).

### Locality-by-Locality Review
1. **Vasundhara:** Nearest `Vasundhara` (`1.58 km`), 2nd `Indirapuram` (`2.29 km`), 3rd `Sanjay Nagar` (`8.29 km`). Dedicated core station inside Vasundhara; `Indirapuram` provides a strong nearby backup within `2.3 km`.
2. **Vaishali:** Nearest `Indirapuram` (`2.29 km`), 2nd `Vasundhara` (`2.64 km`), 3rd `New Tehsil-Loni` (`10.28 km`, sparse 2026-only; next core station is `Sanjay Nagar` at `12.39 km`). No station is physically inside Vaishali, and there is a `>10 km` gap beyond the two SW monitors, though both SW core stations sit within `2.7 km`.
3. **Indirapuram:** Nearest `Indirapuram` (`1.39 km`), 2nd `Vasundhara` (`2.53 km`), 3rd `Sanjay Nagar` (`9.47 km`). Physically well covered by the `Indirapuram` monitor on its western edge, but rated **Moderate candidate coverage** because OSM lacks a `place=suburb` node and the township spans multiple Khands east-to-west, making the `28.6410, 77.3710` web centroid an approximation.
4. **Pratap Vihar:** Nearest `Indirapuram` (`5.06 km`), 2nd `Vasundhara` (`5.42 km`), 3rd `Sanjay Nagar` (`6.26 km`). **Significant coverage gap:** sits right in the geographic gap between the SW cluster and central Ghaziabad, with **zero stations within `5 km`**.
5. **Mohan Nagar:** Nearest `Vasundhara` (`2.64 km`), 2nd `Indirapuram` (`3.95 km`), 3rd `Sanjay Nagar` (`7.84 km`). No station is inside Mohan Nagar (an industrial/GT Road highway corridor whose local micro-environment may differ from residential Vasundhara), and the reference point lacks an OSM `place` node, giving **Moderate candidate coverage**.

---

## 6. Required Coverage Table

| Locality | Reference coordinates | Nearest station | Distance (km) | Other candidate stations | Coverage status |
|---|---|---|---:|---|---|
| Vasundhara | `28.6619725, 77.3732972` *(OSM `place=suburb`)* | Vasundhara | `1.58` | Indirapuram (`2.29 km`), Sanjay Nagar (`8.29 km`) | Good candidate coverage |
| Vaishali | `28.6471629, 77.3346949` *(OSM `place=suburb`)* | Indirapuram | `2.29` | Vasundhara (`2.64 km`), New Tehsil-Loni (`10.28 km`) | Good candidate coverage |
| Indirapuram | `28.6410, 77.3710` *(Approx. web centroid)* | Indirapuram | `1.39` | Vasundhara (`2.53 km`), Sanjay Nagar (`9.47 km`) | Moderate candidate coverage |
| Pratap Vihar | `28.6444638, 77.4097432` *(OSM `place=locality`)* | Indirapuram | `5.06` | Vasundhara (`5.42 km`), Sanjay Nagar (`6.26 km`) | Weak candidate coverage |
| Mohan Nagar | `28.6790, 77.3740` *(Approx. web centroid)* | Vasundhara | `2.64` | Indirapuram (`3.95 km`), Sanjay Nagar (`7.84 km`) | Moderate candidate coverage |

---

## 7. Map & Supporting Evidence

- **Spatial map:** [station_coverage_map.svg](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/backend/research/aqi/docs/station_coverage_map.svg) plots all 5 locality reference points (red diamonds), all 9 CPCB stations (blue circles, distinguishing core 2021–2026 stations from 2026-only sparse stations), and dashed nearest-station geodesic connectors. No locality polygons are drawn because official boundary polygons are not yet available.
- **Distance calculation method:** WGS-84 geodesic distance via `geopy.distance.geodesic`.
- **Coordinate sources:** CPCB station coordinates from `processed/aqi_final_sample.csv`; locality coordinates from `processed/locality_candidates.json` (OSM Nominatim) and `findlatitudeandlongitude.com` (for Indirapuram and Mohan Nagar where OSM lacked `place` nodes).

---

## 8. Final Recommendation

### Best Candidate Station per Locality (V1)
- **Vasundhara** $\rightarrow$ `Vasundhara` (`1.58 km`)
- **Vaishali** $\rightarrow$ `Indirapuram` (`2.29 km`, with `Vasundhara` at `2.64 km` as secondary/IDW partner)
- **Indirapuram** $\rightarrow$ `Indirapuram` (`1.39 km`)
- **Pratap Vihar** $\rightarrow$ `Indirapuram` (`5.06 km`), with `Vasundhara` (`5.42 km`) and `Sanjay Nagar` (`6.26 km`) nearly equidistant — prime candidate for inverse-distance weighting (IDW) rather than single-station assignment.
- **Mohan Nagar** $\rightarrow$ `Vasundhara` (`2.64 km`)

### Sharing Stations Across Multiple Localities
- **Yes, one station can and must serve multiple localities in V1**, because only 2 core monitors (`Vasundhara` and `Indirapuram`) exist in south-west Ghaziabad where all 5 pilot localities are located (`Indirapuram` is the nearest station for Vaishali, Indirapuram, and Pratap Vihar; `Vasundhara` is nearest for Vasundhara and Mohan Nagar).
- **Spatial correlation implication:** Assigning multiple localities to the same station means their V1 AQI component will be identical (under nearest-station) or strongly correlated (under IDW across `Indirapuram` + `Vasundhara`), reducing differentiation between nearby localities in the Neighborhood Quality Score.

### Limitations & V1 Recommendations
1. **Approximation, not direct measurement:** A station measures air quality at a single point; associating it with an entire locality is a spatial approximation, especially for industrial/arterial corridors like **Mohan Nagar** or wide townships like **Indirapuram**.
2. **Flag weak/uncertain localities explicitly:** Mark **Pratap Vihar** (`5.06 km` nearest monitor) as `Weak candidate coverage` in UI/metadata, and confirm official ward centroids for **Indirapuram** and **Mohan Nagar** when municipal GIS boundaries are available.
3. **V1 association rule:** Use **nearest core station** (or **2-to-3 station IDW** across `Indirapuram`, `Vasundhara`, and `Sanjay Nagar` for Pratap Vihar) restricted to the **4 core 2021–2026 stations** so multi-year baselines are not distorted by sparse 2026-only stations (`Wave City`, `Govindpuram`, `Ved Vihar-Loni`, `New Tehsil-Loni`, `Dasna Dehat`).

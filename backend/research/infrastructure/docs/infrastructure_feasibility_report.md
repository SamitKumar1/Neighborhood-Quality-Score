# Infrastructure & Transit Feasibility Report (Task 2.7)

**Status:** Verified for V1 (`Operational` / `Completed` infrastructure separated from `Proposed` future projects)  
**Pilot Localities:** Vasundhara, Vaishali, Indirapuram, Pratap Vihar, Mohan Nagar  
**CRS & Distance Method:** `EPSG:4326` (WGS84 ellipsoidal geodesic distances via `geopy.distance.geodesic`)  
**Evidence Files:** `data/raw/official/projects_register.csv`, `data/processed/transit_stations.geojson`, `data/processed/road_corridors.geojson`, `data/processed/locality_transit_accessibility.csv`, `data/processed/project_locality_impact_sample.csv`

---

## 1. Sources Investigated

| Source | Status | Data Type & Format | Resolution | Licence & Limitations |
|---|---|---|---|---|
| NCRTC / PIB (Namo Bharat RRTS) | **Verified** (status/dates) | Official portal (`HTTP 200`, `525.7 KB`) & PIB releases | Corridor & station operational dates | Official public records; no open GeoJSON API directly on portal |
| DMRC / PIB (Delhi Metro) | **Verified** (status/dates) | Official portal (`HTTP 200`, `5.75 KB` JS shell) & PIB releases | Station opening dates | Operational Blue/Red Line dates verified; Ghaziabad extensions remain `Proposed` |
| GDA & NHAI / PIB (Hindon Elevated Road, DME/NE3) | **Verified** (status/dates) | Agency portals (`gda`: `114 B`, `nhai`: `4.53 KB`) & PIB releases | Corridor completion dates | Official portals lack downloadable GIS geometry feeds |
| OpenStreetMap (Overpass API) | **Verified** (spatial geometry) | `38` unique Metro/RRTS stations + major road geometries (`EPSG:4326`) | Station points & road centerlines | ODbL (`© OpenStreetMap contributors`); requires filtering `network=RapidX` as RRTS and deduplicating node+way pairs; straight-line distance ≠ road access |

---

## 2. Locality Transit & Corridor Accessibility (`locality_transit_accessibility.csv`)

| Locality | Coord. Confidence | Nearest Operational Metro (`km`) | Metro `<= 3 km` / `<= 5 km` | Nearest Operational RRTS (`km`) | DME / NE3 (`km`) | Hindon Elevated (`km`) |
|---|---|---|---:|---|---:|---:|
| Vasundhara | High | Shyam Park (`1.772`) | `4` / `10` | Sahibabad (`0.910`) | `3.398` | `0.220` |
| Vaishali | Medium | Vaishali (`0.552`) | `7` / `21` | Anand Vihar (`1.750`) | `1.624` | `1.210` |
| Indirapuram | Medium | Noida Electronic City (`1.499`) | `3` / `13` | Sahibabad (`3.300`) | `0.634` | `1.371` |
| Pratap Vihar | Medium | Shaheed Sthal (`2.955`) | `1` / `6` | Ghaziabad (`3.138`) | `0.399` | `2.663` |
| Mohan Nagar | **Low** (proxy) | Mohan Nagar (`0.000`*) | `5` / `8` | Sahibabad (`1.966`) | `4.782` | `1.688` |

*\*Mohan Nagar's canonical coordinate (`node:6397652318`) is the Mohan Nagar Metro node itself, so `0.000 km` reflects the proxy point rather than a full locality boundary.*

---

## 3. Many-to-Many Project–Locality Impact & Temporal Rules (`project_locality_impact_sample.csv`)
- **45** Project–Locality links tested across **9** registered projects (`INFRA-01` to `INFRA-09`) × **5** localities.
- **Current vs. Future separation:**
  - `INFRA-01` (`2011-07-14`), `INFRA-02` (`2019-03-08`), `INFRA-03` (`2019-03-09`), `INFRA-06` (`2018-03-30`), `INFRA-07` (`2021-04-01`) are **`Operational`/`Completed`** and active across `2021+` historical analysis.
  - `INFRA-04` (`Sahibabad–Duhai` RRTS) opened **`2023-10-20`** and `INFRA-05` (full corridor incl. `Anand Vihar` RRTS) opened **`2026-02-22`** — historical backtesting must gate these features strictly by `actual_completion_date` to avoid look-ahead leakage.
  - `INFRA-08` (`Noida Electronic City–Sahibabad`) and `INFRA-09` (`Vaishali–Mohan Nagar/Gokulpuri`) remain **`Proposed`** (`eligible_for_current_score = False`) and belong only to Future Score context with explicit DPR-pending disclosures.# Infrastructure & Transit Feasibility Report (Task 2.7)

**Status:** Verified for V1 (`Operational` / `Completed` infrastructure separated from `Proposed` future projects)  
**Pilot Localities:** Vasundhara, Vaishali, Indirapuram, Pratap Vihar, Mohan Nagar  
**CRS & Distance Method:** `EPSG:4326` (WGS84 ellipsoidal geodesic distances via `geopy.distance.geodesic`)  
**Evidence Files:** `data/raw/official/projects_register.csv`, `data/processed/transit_stations.geojson`, `data/processed/road_corridors.geojson`, `data/processed/locality_transit_accessibility.csv`, `data/processed/project_locality_impact_sample.csv`

---

## 1. Sources Investigated

| Source | Status | Data Type & Format | Resolution | Licence & Limitations |
|---|---|---|---|---|
| NCRTC / PIB (Namo Bharat RRTS) | **Verified** (status/dates) | Official portal (`HTTP 200`, `525.7 KB`) & PIB releases | Corridor & station operational dates | Official public records; no open GeoJSON API directly on portal |
| DMRC / PIB (Delhi Metro) | **Verified** (status/dates) | Official portal (`HTTP 200`, `5.75 KB` JS shell) & PIB releases | Station opening dates | Operational Blue/Red Line dates verified; Ghaziabad extensions remain `Proposed` |
| GDA & NHAI / PIB (Hindon Elevated Road, DME/NE3) | **Verified** (status/dates) | Agency portals (`gda`: `114 B`, `nhai`: `4.53 KB`) & PIB releases | Corridor completion dates | Official portals lack downloadable GIS geometry feeds |
| OpenStreetMap (Overpass API) | **Verified** (spatial geometry) | `38` unique Metro/RRTS stations + major road geometries (`EPSG:4326`) | Station points & road centerlines | ODbL (`© OpenStreetMap contributors`); requires filtering `network=RapidX` as RRTS and deduplicating node+way pairs; straight-line distance ≠ road access |

---

## 2. Locality Transit & Corridor Accessibility (`locality_transit_accessibility.csv`)

| Locality | Coord. Confidence | Nearest Operational Metro (`km`) | Metro `<= 3 km` / `<= 5 km` | Nearest Operational RRTS (`km`) | DME / NE3 (`km`) | Hindon Elevated (`km`) |
|---|---|---|---:|---|---:|---:|
| Vasundhara | High | Shyam Park (`1.772`) | `4` / `10` | Sahibabad (`0.910`) | `3.398` | `0.220` |
| Vaishali | Medium | Vaishali (`0.552`) | `7` / `21` | Anand Vihar (`1.750`) | `1.624` | `1.210` |
| Indirapuram | Medium | Noida Electronic City (`1.499`) | `3` / `13` | Sahibabad (`3.300`) | `0.634` | `1.371` |
| Pratap Vihar | Medium | Shaheed Sthal (`2.955`) | `1` / `6` | Ghaziabad (`3.138`) | `0.399` | `2.663` |
| Mohan Nagar | **Low** (proxy) | Mohan Nagar (`0.000`*) | `5` / `8` | Sahibabad (`1.966`) | `4.782` | `1.688` |

*\*Mohan Nagar's canonical coordinate (`node:6397652318`) is the Mohan Nagar Metro node itself, so `0.000 km` reflects the proxy point rather than a full locality boundary.*

---

## 3. Many-to-Many Project–Locality Impact & Temporal Rules (`project_locality_impact_sample.csv`)
- **45** Project–Locality links tested across **9** registered projects (`INFRA-01` to `INFRA-09`) × **5** localities.
- **Current vs. Future separation:**
  - `INFRA-01` (`2011-07-14`), `INFRA-02` (`2019-03-08`), `INFRA-03` (`2019-03-09`), `INFRA-06` (`2018-03-30`), `INFRA-07` (`2021-04-01`) are **`Operational`/`Completed`** and active across `2021+` historical analysis.
  - `INFRA-04` (`Sahibabad–Duhai` RRTS) opened **`2023-10-20`** and `INFRA-05` (full corridor incl. `Anand Vihar` RRTS) opened **`2026-02-22`** — historical backtesting must gate these features strictly by `actual_completion_date` to avoid look-ahead leakage.
  - `INFRA-08` (`Noida Electronic City–Sahibabad`) and `INFRA-09` (`Vaishali–Mohan Nagar/Gokulpuri`) remain **`Proposed`** (`eligible_for_current_score = False`) and belong only to Future Score context with explicit DPR-pending disclosures.
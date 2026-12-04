# Healthcare Data Report — Ghaziabad Pilot Localities

## 1. Sources Investigated & Downloaded
1. **OpenStreetMap (Overpass API)** — `data/raw/osm/healthcare/*_5km.json`
   - **Downloaded:** `274` unique healthcare facilities across 5 km buffers around the 5 locality reference points (`hospital`: `134`, `clinic`: `66`, `pharmacy`: `32`, `doctors`: `20`, `centre`: `9`, `dentist`: `8`, `diagnostic_laboratory`: `5`).
   - **License:** ODbL (`© OpenStreetMap contributors`, `https://www.openstreetmap.org/copyright`).
2. **ABDM Health Facility Registry (`facility.abdm.gov.in` / `hfr.abdm.gov.in` -> `nhpr.abdm.gov.in`)**
   - Public search form supports `State = Uttar Pradesh`, `District = Ghaziabad`, `Facility Type`, `Ownership`, and `ICU Services`, **but every search is gated by a mandatory image math CAPTCHA**. No bulk CSV/Excel/JSON downloads exist.
3. **MoHFW — *Health Dynamics of India 2024–25* (formerly *Rural Health Statistics*)** — `data/raw/other_sources/mohfw_health_dynamics_2024_25.pdf`
   - **Granularity:** Strictly **district-aggregated counts** (not facility-level coordinates). For **Ghaziabad District**: `150` Rural + `84` Urban Sub Centres, `16` Rural + `53` Urban PHCs, `5` Rural + `0` Urban CHCs, `3` Standalone District Hospitals.
4. **UP Health / ABDM UP & Ghaziabad District Portal**
   - `abdmup.uphealthfacility.in` reports `2,500` Verified HFR facilities in Ghaziabad (aggregate KPI only, no coordinates).
   - `ghaziabad.nic.in/en/public-utility-category/hospitals/` (`data/raw/up_health/ghaziabad_nic_hospitals.html`) lists District Combined Hospital and MMG District Hospital.
   - `ghaziabad.nic.in` Quick Links hosts *Ayushman Bharat Hospital List, Ghaziabad* (`data/raw/up_health/ghaziabad_ayushman_hospitals_2025.pdf`).
   - `www.nhp.gov.in`, `dgmhup.gov.in`, and `uphealth.up.gov.in` failed to respond / timed out.

## 2. Healthcare Classification, Ownership & Capacity Coverage
- **Distinguishable types in `healthcare_facilities.csv`:** `hospital` (`134`), `clinic` (`66`), `pharmacy` (`32`, kept separate from hospitals/clinics), `doctors` (`20`), `centre` (`9`), `dentist` (`8`), `diagnostic_laboratory` (`5`).
- **Ownership (`operator:type`):** Available for only `14 / 274` (`5.1%`) OSM records.
- **Bed capacity (`beds` / `healthcare:capacity`):** Available for only `2 / 274` (`0.7%`) OSM records.

## 3. Preliminary Proximity Summary (from `facility_accessibility_sample.csv`)
| Locality | Hospitals <= 1 km | Hospitals <= 3 km | Hospitals <= 5 km | Nearest Hospital | Nearest Clinic |
|---|---:|---:|---:|---|---|
| **Vasundhara** | `1` | `18` | `55` | `0.819 km` (Prem Dharam Hospital) | `0.933 km` (UPHC Sarswati Colony) |
| **Vaishali** | `7` | `29` | `85` | `0.497 km` (Sarvodaya Hospital) | `0.494 km` (Doctor Bhargava Clinic) |
| **Indirapuram** | `5` | `29` | `51` | `0.391 km` (Unnamed OSM hospital) | `0.371 km` (Aditya Orthopaedics Clinic) |
| **Pratap Vihar** | `6` | `15` | `53` | `0.062 km` (Saras Health Care Pvt Ltd) | `1.024 km` (Dr D.D Sharma Clinic) |
| **Mohan Nagar** | `0` | `5` | `45` | `1.586 km` (Shiv Krishna Hospital) | `0.963 km` (Aakash Medicare) |

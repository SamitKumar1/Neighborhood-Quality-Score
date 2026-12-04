# School Data Report — Ghaziabad Pilot Localities

## 1. Sources Investigated & Downloaded
1. **OpenStreetMap (Overpass API)** — `data/raw/osm/education/*_5km.json`
   - **Downloaded:** `186` unique education facilities (`school`: `158`, `college`: `20`, `kindergarten`: `6`, `university`: `2`) across 5 km buffers around the 5 locality reference points.
   - **License:** ODbL (`© OpenStreetMap contributors`, `https://www.openstreetmap.org/copyright`).
2. **Samagra Shiksha Uttar Pradesh** (`https://samagrashikshaup.in/`) — `data/raw/up_education/samagra_shiksha_ghaziabad_schools.json`
   - **Downloaded:** `752` official Ghaziabad school records (`Bhojpur`: 223, `Loni`: 103, `Muradnagar`: 120, `Nagar Ghaziabad`: 223, `Rajapur`: 83) with **official 11-digit UDISE codes** via public `Home/GetBlockName` and `Home/GetSchoolName` endpoints.
   - **Limitation:** The detail view (`Home/SchoolDetailsAndTeacher`) fails due to 404 JS scripts (`UP_Block.js`, `svg-map.js`), so **coordinates, management, and category are not exposed**.
3. **UDISE+ (`https://kys.udiseplus.gov.in/`, `https://udiseplus.gov.in/`)**
   - `kys.udiseplus.gov.in/#/region` (public without login/CAPTCHA) reports **`2,713` total schools** in Ghaziabad District (2025–26).
   - Individual school search (`kys.udiseplus.gov.in/#/home`) is gated by an **image CAPTCHA**.
   - Bulk microdata (`microdata.udiseplus.gov.in`), archives (`data.udiseplus.gov.in/archive`), and APIs (`developer.udiseplus.gov.in`) require **login / official data request / production credentials**.
   - `schoolgis.udiseplus.gov.in` and `schoolgis.nic.in` failed to return Ghaziabad school coordinates (JS error / SSL `ERR_CERT_COMMON_NAME_INVALID`).

## 2. School Classification & Ownership Coverage
- **Types distinguishable in OSM:** `school` (`158`), `college` (`20`), `kindergarten` (`6`), `university` (`2`).
- **Government vs. Private ownership:** Only `33 / 186` (`17.7%`) OSM education records include `operator:type`. Ownership is **never inferred from school names**; unknown values remain `null`.
- **Education level:** Only `12 / 186` (`6.5%`) OSM records include `grades`, `education`, or `isced:level`.

## 3. Preliminary Proximity Summary (from `facility_accessibility_sample.csv`)
| Locality | Schools <= 1 km | Schools <= 3 km | Schools <= 5 km | Nearest School (Geodesic) |
|---|---:|---:|---:|---|
| **Vasundhara** | `4` | `21` | `53` | `0.263 km` (Amity International School) |
| **Vaishali** | `2` | `31` | `158` | `0.461 km` (M.S. Tutorial) |
| **Indirapuram** | `3` | `27` | `68` | `0.575 km` (Vivekanand Global School) |
| **Pratap Vihar** | `1` | `8` | `34` | `0.397 km` (Santhosh Deemed To Be Uniersity) |
| **Mohan Nagar** | `2` | `15` | `38` | `0.516 km` (Institute of Technology and Science) |

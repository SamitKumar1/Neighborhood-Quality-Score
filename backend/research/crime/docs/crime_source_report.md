# Crime and Safety Data Source Report — Ghaziabad, Uttar Pradesh

## 1. Sources Investigated

### A. Official Sources
1. **National Crime Records Bureau (NCRB)** — `https://www.ncrb.gov.in/` (resolves to `https://www.ncrb.mha.gov.in/`)
   - *Crime in India* Table Content (`crime-in-india-table-content.html`) and Additional Tables (`crime-in-india-additional-table.html`).
   - **Authentication:** None required (publicly downloadable, though `ncrb.mha.gov.in` requires SSL verification bypass or updated CA bundle in Python `requests`).
2. **Uttar Pradesh Police / State Crime Records Bureau (SCRB)** — `https://uppolice.gov.in/`
   - SCRB page (`pages/en/topmenu/police-units/state-crime-record-bureau-(scrb)/en-state-crime-record-bureau-(scrb)`) and Crime Hub (`article/en/crime`).
   - **Finding:** SCRB states it publishes *"Crime in U.P."* and forwards data to NCRB, but **no downloadable "Crime in U.P." reports, district-wise tables, or datasets are hosted on `uppolice.gov.in`**.
   - **CCTNS Reports (`cctnsup.gov.in/cctnsweb/login.aspx`):** Requires authentication; not publicly accessible.
3. **Ghaziabad Police Commissionerate** — `https://ghaziabadpolice.up.gov.in/` (DNS does not resolve: `nodename nor servname provided, or not known`), hosted instead under `https://uppolice.gov.in/` (`commgzb`) and `https://ghaziabad.nic.in/en/police/`.
   - **Publicly accessible:** Officer directory (`frmOfficials.aspx?commgzb`), daily Hindi press notes (`frmPressRelease.aspx?commgzb`), RTI 17-point disclosure PDF (`RTI_202602131253538761.pdf` with Zone -> ACP -> Police Station hierarchy), and `ghaziabad.nic.in/en/police/` (25-station CUG directory).
   - **Not publicly available:** No Crime Analytics Portal, no police-station-level crime statistics, and no jurisdiction boundary maps/Gazette notification PDFs.

### B. Other Official / Open Government Portals
4. **Open Government Data (OGD) Platform India (`https://www.data.gov.in/`)**
   - **Coverage:** Mirrors NCRB *Crime in India* catalogs (`1971–1978`, `2001–2014`, `2021`, `2022`, `2023`).
   - **Ghaziabad & Locality Searches:** Searches for `"Indirapuram"`, `"Vasundhara"`, `"Pratap Vihar"`, `"Mohan Nagar"`, `"Vaishali"`, and `up.data.gov.in` `"crime"` returned **0 Ghaziabad locality/police-station crime datasets**.
   - **2022 District-wise CSVs (`catalog/crime-india-2022`):** Contains 10 District-wise CSVs (same underlying NCRB 2022 tables already downloaded directly as `.xlsx` from `ncrb.mha.gov.in`).
   - **2023 & 2024 Status:** `catalog/crime-india-2023` has no district-wise crime count tables (only AHT unit counts); `catalog/crime-india-2024` redirects to `/not-found`.
   - **Authentication / CAPTCHA:** All CSV/XLS/JSON downloads are gated behind a `"Download purpose"` modal with a mandatory image CAPTCHA; API access requires login. No files downloaded from `data.gov.in`.

### C. Secondary Sources
5. **Dataful — District Crimes** — `https://distcrimes.dataful.in/`
   - **Original publisher:** NCRB (*Crime in India* 2001–2024).
   - **Mirror platform:** Dataful (Factly).
   - **Coverage:** 15 datasets covering 2001–2024 across 741 districts & 337 police units (Ghaziabad LGD Code: 145).
   - **Authentication & Paywall:** **Login and paid subscription required** to download CSV/XLSX/Parquet (`₹2,499` per dataset or `₹20,000` for all 15 datasets). Only metadata, schemas, and a 10-row sample preview are public. No files downloaded.

---

## 2. Downloaded Datasets Inventory

| Local File (`backend/research/crime/raw/`) | Source | Format | Year(s) | Reporting Unit | Download Status |
|---|---|---|---|---|---|
| `ncrb/ncrb_2022_districtwise_ipc.xlsx` | NCRB CII 2022 ([link](https://www.ncrb.mha.gov.in/uploads/files/1-DistrictwiseIPCCrimes20221.xlsx)) | `.xlsx` | 2022 | District | Downloaded (`652,072` B) |
| `ncrb/ncrb_2022_districtwise_sll.xlsx` | NCRB CII 2022 ([link](https://www.ncrb.mha.gov.in/uploads/files/2-DistrictwiseSLLCrimes20221.xlsx)) | `.xlsx` | 2022 | District | Downloaded (`394,783` B) |
| `ncrb/ncrb_2022_districtwise_women.xlsx` | NCRB CII 2022 ([link](https://www.ncrb.mha.gov.in/uploads/files/3-DistrictwiseCrimeagainstWomen20221.xlsx)) | `.xlsx` | 2022 | District | Downloaded (`247,514` B) |
| `ncrb/ncrb_2022_districtwise_children.xlsx` | NCRB CII 2022 ([link](https://www.ncrb.mha.gov.in/uploads/files/4-DistrictwiseCrimeagainstChildren2022.xlsx)) | `.xlsx` | 2022 | District | Downloaded (`306,693` B) |
| `ncrb/ncrb_2021_districtwise_ipc.xlsx` | NCRB CII 2021 ([link](https://www.ncrb.gov.in/uploads/nationalcrimerecordsbureau/post/16730065601DistrictwiseIPCCrimes2021.xlsx)) | `.xlsx` | 2021* | District | Downloaded (`666,132` B) |
| `ncrb/ncrb_2021_districtwise_cyber.xlsx` | NCRB CII 2021 ([link](https://www.ncrb.gov.in/uploads/nationalcrimerecordsbureau/post/16730068309DistrictwiseCyberCrimes2021.xlsx)) | `.xlsx` | 2021* | District | Downloaded (`222,327` B) |
| `ncrb/ncrb_2022_megacity_ipc_2020_2022.xlsx` | NCRB CII 2022 Table 1B.1 ([link](https://www.ncrb.gov.in/uploads/nationalcrimerecordsbureau/custom/1701924304TABLE1B1.xlsx)) | `.xlsx` | 2020–2022 | Metropolitan City | Downloaded (`11,961` B) |
| `ncrb/ncrb_2022_megacity_ipc_crimehead_2022.xlsx` | NCRB CII 2022 Table 1B.4 ([link](https://www.ncrb.gov.in/uploads/nationalcrimerecordsbureau/custom/1701926426TABLE1B4.xlsx)) | `.xlsx` | 2022 | Metropolitan City | Downloaded (`91,145` B) |
| `ncrb/ncrb_2022_megacity_ipc_2020_2022.pdf` | NCRB CII 2022 Table 1B.1 ([link](https://www.ncrb.gov.in/uploads/nationalcrimerecordsbureau/custom/1701924283TABLE1B1.pdf)) | `.pdf` | 2020–2022 | Metropolitan City | Downloaded (`119,165` B) |
| `ghaziabad_police/ghaziabad_nic_police_stations.html` | Ghaziabad District Portal ([link](https://ghaziabad.nic.in/en/police/)) | `.html` | Current | Police Station list | Downloaded (`127,952` B) |
| `ghaziabad_police/ghaziabad_commissionerate_rti_2026.pdf` | UP Police RTI (`commgzb`) ([link](https://uppolice.gov.in/site/writereaddata/RTI/RTI_202602131253538761.pdf)) | `.pdf` | 2026 | Zone / ACP / Station | Downloaded (`737` KB) |

*\*Note: Cell `A1` inside the 2021 districtwise workbooks reads `2020` despite being published under NCRB's `year=2021` archive.*

## 3. Key Limitations

1. **District-wise supplementary Excel tables for 2023 and 2024** could not be located or downloaded from the official NCRB sources investigated as of 2 December 2026 (`ncrb.mha.gov.in` `year=2023` and `year=2024` Additional Tables returned 0 files).
2. **2020 coverage in downloaded files is Metropolitan-city only** (from Table 1B.1 in the 2022 release); no 2020 district-wise file was downloaded or inspected.
3. **No police-station-level crime statistics** are publicly available from UP Police, Ghaziabad Police, or NCRB.
4. **No official jurisdiction boundary polygons** exist for Ghaziabad police stations.

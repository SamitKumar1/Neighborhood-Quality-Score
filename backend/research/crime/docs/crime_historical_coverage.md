# Crime Dataset Historical Coverage — Ghaziabad, Uttar Pradesh

## 1. Year-Wise Availability

| Period | Official NCRB (`ncrb.mha.gov.in`) | UP Police / SCRB (`uppolice.gov.in`) | Secondary Mirror (`distcrimes.dataful.in`) |
|---|---|---|---|
| **1953–2000** | Historical *Crime in India* PDFs listed under Previous Publications (national/state level; not district-wise machine-readable Excel). | Not publicly downloadable as structured tables. | Not covered. |
| **2001–2016** | Annual *Crime in India* reports & tables. | Not publicly downloadable as structured tables. | Covered (paid): Total IPC/BNS, Women, Children, SC/ST datasets start at **2001**. |
| **2020** | **Downloaded (Metropolitan-city only):** Mega-city Table 1B.1 in the 2022 release includes **2020** (`7,328` IPC crimes for Ghaziabad Metropolitan City). **No 2020 district-wise file was downloaded or inspected.** | Not publicly downloadable. | Covered (paid): IPC/BNS by Crime Head (2017–2020). |
| **2021** | **Downloaded:** District-wise IPC (`16730065601DistrictwiseIPCCrimes2021.xlsx`, see Data Quality note on `2020` header) & District-wise Cyber (`16730068309DistrictwiseCyberCrimes2021.xlsx`), plus Mega-city Table 1B.1 (`12,259` IPC crimes). | Not publicly downloadable. | Covered (paid). |
| **2022** | **Downloaded:** District-wise IPC, SLL, Women, Children (`.xlsx`), plus Mega-city Table 1B.1 & 1B.4 (`.xlsx` & `.pdf`). | Not publicly downloadable. | Covered (paid). |
| **2023** | District-wise supplementary Excel tables for 2023 could not be located or downloaded from the official NCRB sources investigated as of 2 December 2026 (`crime-in-india-additional-table.html?year=2023` & `table-content.html?year=2023` returned 0 files; `crime-in-india-year-wise.html?year=2023` hosted only Hindi introductory/snapshot PDFs, e.g., `8-2023.pdf` covering 1981–2022). | Not publicly downloadable. | **Claimed / Previewed (paid):** Datasets 1–3, 5, 7, 9–15 extend through 2023–2024. |
| **2024** | District-wise supplementary Excel tables for 2024 could not be located or downloaded from the official NCRB sources investigated as of 2 December 2026 (`crime-in-india-year-wise.html?year=2024` showed 0 CII 2024 tables and a notice that the Hindi edition is coming soon). | Not publicly downloadable. | **Claimed / Previewed (paid):** 12 of 15 datasets extend through **2024** (2024 rows visible in Dataset 14 preview). |

> **Note on `data.gov.in`:** OGD India (`data.gov.in`) mirrors historical NCRB district-wise CSVs for **1971–1978**, **2001–2012**, **2013**, **2014**, and **2022** (`catalog/crime-india-2022`, 10 district-wise CSVs), all gated behind an image CAPTCHA; `catalog/crime-india-2023` has no district-wise crime count tables, and `catalog/crime-india-2024` returns `/not-found`.

## 2. Reporting Frequency

- **Annual only:** All official NCRB *Crime in India* datasets are **annual** calendar-year aggregates.
- **Monthly / Quarterly data:** **Not publicly available** from NCRB, UP Police SCRB, or Ghaziabad Police Commissionerate.

## 3. Crime Categories Available by Period (Downloaded Official Files)

- **2020–2022 (Mega-City Total IPC, Table 1B.1):** Total Cognizable IPC Crimes, 2011 Census population (`23.6` lakhs), Crime Rate (`418.0`), Chargesheeting Rate (`52.0%` in 2022).
- **2021 (District-wise Cyber):** 51 columns covering IT Act (Sec. 65, 66, 66C, 66D, 67, etc.), IPC cyber-related offences, and SLL cyber offences (`558` total cyber crimes in Ghaziabad District).
- **2022 (District-wise IPC):** 144 columns covering Offences Affecting the Human Body (Murder `107`, Culpable Homicide `32`, Causing Death by Negligence `359`, Dowry Deaths, Hurt, Kidnapping), Offences Against Women (Rape `103`, Assault, Cruelty), Offences Against Public Tranquillity, Property Crimes (Theft, Burglary `237`, Robbery `82`, Dacoity), Economic Offences, and Total Cognizable IPC (`14,704`).
- **2022 (District-wise SLL):** 93 columns covering Women-related Acts, Children-related Acts (POCSO `239`), SC/ST Prevention of Atrocities, Arms Act (`1,736`), Excise Act (`964`), NDPS Act (`708`), IT Act, and Total Cognizable SLL (`5,252`).
- **2022 (District-wise Women & Children):** Dedicated breakdowns by IPC+SLL crime heads (`1,597` total crimes against women in Ghaziabad District).

## 4. Legal Framework Transition (IPC to BNS in 2024)

- India replaced the **Indian Penal Code (IPC, 1860)** with the **Bharatiya Nyaya Sanhita (BNS, 2023)** effective **1 July 2024**.
- **All downloaded official NCRB datasets (2020–2022) are 100% under IPC / SLL** (2020 at Metropolitan-city resolution; 2021–2022 at District and Metropolitan-city resolutions).
- Because district-wise supplementary Excel tables for 2024 could not be located or downloaded from the official NCRB sources investigated as of 2 December 2026, **official BNS-era (post-July 2024) district statistics are not present** in the downloaded raw files.
- Secondary platforms (Dataful Dataset 5: *IPC/BNS Crimes by Crime Head 2021–2024*) combine IPC and BNS under a single series; any future ingestion of 2024 data must **not** directly compare raw IPC crime-head counts against BNS crime-head counts without an official NCRB concordance mapping, as section numbers and offence definitions changed in mid-2024.

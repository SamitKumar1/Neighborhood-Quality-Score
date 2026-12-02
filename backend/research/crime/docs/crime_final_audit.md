# Final Audit — Ghaziabad Historical Crime Dataset (`ghaziabad_crime_by_year.csv`)

**Audit Date:** 2 December 2026  
**Scope:** Independent audit of [ghaziabad_crime_by_year.csv](file:///Users/samitkumar/Desktop/Dataset%20Collection/ghaziabad_crime_data/ghaziabad_crime_by_year.csv) (`1,255` rows), [flagged_cells.csv](file:///Users/samitkumar/Desktop/Dataset%20Collection/ghaziabad_crime_data/flagged_cells.csv), [source_differences.csv](file:///Users/samitkumar/Desktop/Dataset%20Collection/ghaziabad_crime_data/source_differences.csv), and all raw UP Police SCRB and NCRB source files. Original downloaded files were not modified and no extracted values were silently altered.

---

## 1. Historical Coverage Audit

Full year-by-year breakdown is recorded in [crime_year_coverage.csv](file:///Users/samitkumar/Desktop/Dataset%20Collection/ghaziabad_crime_data/crime_year_coverage.csv).

- **`UP_SCRB` (District-level, 2010–2016):**
  - **2010–2013:** `2` series per year (`Total Cognizable Cases (IPC)` and `Total Cognizable Cases (LL & SA)` from Table-6 and Table-7 of the 2014 report).
  - **2014–2015:** `11` rows per year (Table-6 IPC, Table-7 LL & SA, and 9 Crime Against Property heads). *Crime Against Body* (Table-8) is flagged due to rotated/reversed PDF text.
  - **2016:** `16` rows (Table-6 IPC, Table-7 LL & SA, Table-8A Public Tranquillity, Table-8B Property).
  - **2017–2024 (Missing):** No *Crime in Uttar Pradesh* PDFs for 2017–2024 were located on `uppolice.gov.in` as of 2 December 2026.
- **`NCRB` (District-level, 2014–2022):**
  - **2014–2015:** `88` IPC crime heads per year.
  - **2016:** `35` IPC crime heads (NCRB's 2016 Districtwise IPC file has a condensed schema).
  - **2017–2022:** `142–143` IPC crime heads per year.
  - **2023–2024 (Missing):** District-wise supplementary Excel tables for 2023 and 2024 could not be located or downloaded from the official NCRB sources investigated as of 2 December 2026.
- **`NCRB` (Metropolitan-City-level, 2020–2022):**
  - **2020–2021:** `1` row per year (`Total Cognizable IPC Crimes` from Table 1B.1: `7,328` in 2020; `12,259` in 2021).
  - **2022:** `142` rows (`Total Cognizable IPC Crimes = 9,860` from Table 1B.1 + `141` crime-head incidences from Table 1B.4).

---

## 2. Crime Category Consistency

Full cross-source and cross-year mapping is documented in [crime_category_mapping.csv](file:///Users/samitkumar/Desktop/Dataset%20Collection/ghaziabad_crime_data/crime_category_mapping.csv).

- **IPC Naming Variations (Comparable with Care):**
  - `Total Cognizable Cases (IPC)` (UP_SCRB 2010–2016) and `Total Cognizable IPC crimes` (NCRB 2014–2022) match identically in all 3 overlapping years (`10,088`, `9,514`, `10,939`).
  - `Theft` (UP_SCRB 2014–2015, NCRB 2014–2016) vs. `Total Theft` (UP_SCRB 2016) vs. `Theft (Total) (Col.92+Col.93)` (NCRB 2019–2022) represent the same IPC theft total, with newer tables breaking out Auto Theft vs. Other Theft.
- **Legal & Scope Distinctions (Do Not Merge):**
  - **IPC vs. SLL / LL & SA:** `IPC` covers Indian Penal Code offences; `LL & SA` (Local Laws & Special Acts in UP_SCRB) / `SLL` (Special & Local Laws in NCRB) cover statutory acts.
  - **UP_SCRB `LL & SA` 2016 Scope Break:** UP_SCRB Table-7 reports `141,299` (2014) and `192,634` (2015) including Motor Vehicles Act / petty offences, then drops to `8,119` (2016) after excluding them (retroactively revising 2014 to `6,065` and 2015 to `7,512` in the 2016 report). **2010–2015 LL & SA totals must not be trended against 2016.**
  - **District vs. Metropolitan City:** Ghaziabad District (`14,704` IPC, `107` murders in 2022) and Ghaziabad Metropolitan City (`9,860` IPC, `61` murders in 2022) are **non-comparable geographic units**.
  - **IPC → BNS Transition (1 July 2024):** Any future 2024+ BNS data cannot be directly merged with pre-July 2024 IPC categories without an official concordance table.

---

## 3. Missing-Value Audit

- **Flagged Cells (`flagged_cells.csv`):** Verified **2** entries—UP_SCRB 2014 (p. 30) and 2015 (p. 28) *Crime Against Body (Table 8)*, where landscape/vertical PDF text extracted reversed (`'TSNIAGA LATOT EMIRC YDOB'`). Both remain excluded from `ghaziabad_crime_by_year.csv` and were **not** coerced to `0`.
- **Zero vs. Unavailable:**
  - Actual `0` values in `ghaziabad_crime_by_year.csv` (e.g., `Dacoity With Murder = 0` in 2014–2016) reflect printed `0`s in the official tables.
  - Missing years (`UP_SCRB` 2017–2024, `NCRB` 2023–2024) and omitted categories (e.g., `UP_SCRB` Table-8 2014–2015) are **unavailable/unextracted**, never zero.

---

## 4. Duplicate & Integrity Checks

All programmatic checks passed in [crime_validation_summary.csv](file:///Users/samitkumar/Desktop/Dataset%20Collection/ghaziabad_crime_data/crime_validation_summary.csv):

- **Rows & Nulls:** `1,255` rows, `0` null cells.
- **Duplicates:** `0` exact duplicate rows and `0` duplicate `(year, source, area_type, area_name, crime_head)` keys.
- **Data Types & Bounds:** `cases_registered` is `int64` with `0` negative values.
- **District vs. City Separation:** `area_type` cleanly separates `district` (`1,111` rows) and `city` (`144` rows).
- **Cross-Source Verification:** All **15** matched `(year, crime_head)` comparisons between `UP_SCRB` and `NCRB` for `2014–2016` reproduced with **`0` mismatches** (`source_differences.csv` has `0` difference rows).

---

## 5. Source Traceability

Every row (`1,255 / 1,255`) retains `source`, `year`, `area_type`, `area_name`, `crime_head`, `report_name`, and `page_number` (PDF page number for `UP_SCRB`; Excel sheet name and row number for `NCRB`), with full URLs and table numbers documented in [sources.md](file:///Users/samitkumar/Desktop/Dataset%20Collection/ghaziabad_crime_data/sources.md).

---

## 6. V1 Recommendation & Unresolved Limitations

- **Recommendation:** **Yes — the historical dataset (`2010–2022` District IPC, `2020–2022` Metropolitan City IPC) is reliable enough for district-level (and separate city-level) contextual presentation in V1**, provided that:
  1. It is displayed strictly as **Ghaziabad district/city macro context** (never divided or scored across Vasundhara, Vaishali, Indirapuram, Pratap Vihar, or Mohan Nagar).
  2. `district` and `city` figures are never merged.
  3. UP_SCRB `LL & SA` 2014–2015 vs. 2016 are not plotted as a continuous series.
- **Unresolved Limitations:**
  1. **No 2023–2024 official district-wise NCRB Excel data** located as of 2 December 2026 (nor 2017–2024 UP_SCRB PDFs).
  2. **No police-station-level or locality-level crime counts** or verified station jurisdiction boundary polygons.
  3. **Rotated Table-8 (Crime Against Body)** in UP_SCRB 2014–2015 remains flagged/unextracted (though NCRB 2014–2015 Excel files cover Murder, Rape, Kidnapping, etc. cleanly for those same years).

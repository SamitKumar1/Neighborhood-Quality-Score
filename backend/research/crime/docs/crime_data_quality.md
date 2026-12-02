# Crime Dataset Data Quality Assessment

## 1. Structural & Schema Issues in Official NCRB Excel Files

Inspected via [inspect_ncrb_excel.py](file:///Users/samitkumar/Desktop/Dataset%20Collection/backend/research/crime/scripts/inspect_ncrb_excel.py) and [inspect_crime_categories.py](file:///Users/samitkumar/Desktop/Dataset%20Collection/backend/research/crime/scripts/inspect_crime_categories.py):

1. **Multi-Row Merged Headers (4–5 header rows):**
   - NCRB `.xlsx` files are formatted for visual presentation rather than direct tabular ingestion.
   - Standard `pandas.read_excel()` produces `Unnamed: 1`, `Unnamed: 2`, ..., `Unnamed: 143`, with all columns cast to `object` (`dtype('O')`).
   - Programmatic extraction requires unmerging cells and forward-filling parent category headers across columns (implemented in [extract_ghaziabad_records.py](file:///Users/samitkumar/Desktop/Dataset%20Collection/backend/research/crime/scripts/extract_ghaziabad_records.py)).

2. **Embedded State Separator Rows & Missing Values:**
   - District-wise sheets interleave state header rows (e.g., `State: Uttar Pradesh` in column 2 with `NaN` across all numeric columns) and state/national total rows.
   - As a result, `df.isnull().sum() > 0` triggers for 100% of columns in raw `read_excel()` loads, and `df.duplicated().sum()` reports 37–46 "duplicate" rows (which are actually blank/separator rows).
   - Once filtered to the Ghaziabad record, **0 missing values** and **0 duplicates** remain in [ghaziabad_crime_sample.csv](file:///Users/samitkumar/Desktop/Dataset%20Collection/backend/research/crime/processed/ghaziabad_crime_sample.csv).
   - **Important Caveat — Structural Consistency ≠ Completeness:** Passing validation (0 nulls, 0 duplicates, non-negative integers) establishes **structural consistency of the extracted sample**, not completeness or accuracy of the underlying official reporting:
     - The 29 rows represent **selected reporting units and years** (2020–2022 Metropolitan-city total IPC; 2021 District cyber; 2022 District selected IPC, SLL, and Women heads).
     - District and Metropolitan-city records remain strictly separate.
     - **Missing years or crime categories in the sample must NOT be interpreted as zero crimes** (e.g., 2020 has no District-level rows because no 2020 district-wise file was downloaded/inspected; 2021 has only Cyber at District level in this sample).

## 2. Official NCRB Publishing & Labeling Errors Observed

1. **Year Label Mismatch in 2021 Districtwise Files:**
   - `16730065601DistrictwiseIPCCrimes2021.xlsx` and `16730068309DistrictwiseCyberCrimes2021.xlsx` are linked on `ncrb.mha.gov.in` under `year=2021` (`Districtwise IPC Crimes_2021`, `Districtwise Cyber Crimes_2021`), **yet Row 1 inside both workbooks reads `Districtwise IPC Crimes - 2020` and `Districtwise Cyber Crimes - 2020`**.
   - **Risk:** If automated pipelines trust cell `A1` blindly, 2021 files may be mislabeled as 2020 (or vice versa if NCRB accidentally uploaded 2020 data under 2021 links).

2. **Mismatched Table Upload in 2021 `TABLE 1B.4`:**
   - Under `crime-in-india-table-content.html?year=2021`, the file `1679650104TABLE1B4.xlsx` is identical in size (`140,100` bytes) and content to the **34-city (1–2M population)** table from Additional Tables, and **omits Ghaziabad and the other 18 Mega Cities (>2M)**.

3. **Inconsistent Column Naming & Formatting:**
   - District column is variously named `State/UT/District`, `State/District`, or `District`.
   - Mega-city names include embedded newlines: `'Ghaziabad\n(Uttar Pradesh)'`.

## 3. Reporting-Unit Discrepancies (District vs. Metropolitan City)

In 2022, NCRB reports **two distinct, non-interchangeable** figures for Ghaziabad:

| Metric (2022) | Ghaziabad (District) | Ghaziabad (Metropolitan City) | Difference |
|---|---|---|---|
| Total Cognizable IPC Crimes | `14,704` | `9,860` | `+4,844` (`+49.1%` in District) |
| Murder (Sec. 302 IPC) | `107` | `61` | `+46` (`+75.4%` in District) |

- **Why:** The *Metropolitan City* unit corresponds to the urban agglomeration / 2011 Census city boundary (`23.6` lakh population base), whereas *Ghaziabad District* includes peri-urban and rural police jurisdictions outside the city boundary.
- **Rule:** Never merge or average District and Metropolitan City figures.

## 4. PDF Extraction Reliability

Tested via [extract_crime_pdf.py](file:///Users/samitkumar/Desktop/Dataset%20Collection/backend/research/crime/scripts/extract_crime_pdf.py) on `ncrb_2022_megacity_ipc_2020_2022.pdf` (`TABLE 1B.1`):
- `pdfplumber.extract_tables()` **collapsed the entire Ghaziabad row into Column 0** as a single concatenated string (`'Ghaziabad 6 7328 12259 9860 23.6 418.0 52.0 (Uttar Pradesh)'`) and reordered `Ghaziabad` ahead of `SL=6`, leaving columns 1–7 empty (`''`).
- By contrast, the official `.xlsx` (`ncrb_2022_megacity_ipc_2020_2022.xlsx`) preserves exact numeric cells `[6, 'Ghaziabad\n(Uttar Pradesh)', 7328, 12259, 9860, 23.6, 418, 52]`.
- **Conclusion:** Official NCRB PDFs should **not** be parsed automatically without cell-level validation against Excel sources.

## 5. Legal Definition Changes (IPC → BNS)

- The transition from IPC (1860) to BNS (2023) on **1 July 2024** breaks year-over-year continuity for offence-level categories in 2024 and beyond; any future comparison across IPC and BNS years requires an official concordance mapping. District-wise supplementary Excel tables for 2023 and 2024 could not be located or downloaded from the official NCRB sources investigated as of 2 December 2026.

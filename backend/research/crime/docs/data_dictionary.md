# Data Dictionary — `ghaziabad_crime_by_year.csv`

Main dataset path: `backend/research/crime/data/processed/ghaziabad_crime_by_year.csv` (`1,255` rows, `8` columns).

| Column | Type | Allowed Values / Format | Description |
|---|---|---|---|
| `year` | `int64` | `2010`–`2022` | Calendar year of the reported crime count. |
| `source` | `string` | `UP_SCRB`, `NCRB` | Official publishing agency: UP Police State Crime Records Bureau (`UP_SCRB`) or National Crime Records Bureau (`NCRB`). |
| `area_type` | `string` | `district`, `city` | Geographic reporting unit type. `district` = Ghaziabad District; `city` = Ghaziabad Metropolitan City (19 Mega Cities >2M pop). **Must never be merged.** |
| `area_name` | `string` | `Ghaziabad`, `Ghaziabad (Metropolitan City)` | Reporting unit name as represented in the source. |
| `crime_head` | `string` | Exact source label | Crime category/head as printed in the official UP_SCRB PDF or NCRB Excel table (e.g., `Murder (Sec.302 IPC)`, `Total Cognizable IPC crimes`). |
| `cases_registered` | `int64` | Non-negative integer (`>= 0`) | Official count of registered cases (Incidence `I` in NCRB Mega-City Table 1B.4). |
| `report_name` | `string` | Title + filename | Official report title and source filename for row-level provenance. |
| `page_number` | `string` | Page number or `Sheet row N` | PDF page number (for `UP_SCRB`) or Excel sheet name + 1-based row number (for `NCRB`). |

## Supporting Files in `data/processed/`
- `source_differences.csv`: Cross-source comparison between `UP_SCRB` and `NCRB` for `2014–2016` (`0` disagreements across `15` matched pairs).
- `flagged_cells.csv`: Cells that could not be extracted cleanly (`2` rotated PDF tables in UP_SCRB 2014 p.30 and 2015 p.28), excluded rather than guessed.
- `audit/crime_year_coverage.csv`: Year-by-year availability matrix (`2010–2024`) by `source` and `area_type`.
- `audit/crime_category_mapping.csv`: Cross-source and cross-year crime-head comparability rules.
- `audit/crime_validation_summary.csv`: Programmatic audit check results (`7/7` PASS).

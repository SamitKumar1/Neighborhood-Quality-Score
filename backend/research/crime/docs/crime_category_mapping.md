# Crime Category Mapping & Comparability Rules

Detailed machine-readable table: [crime_category_mapping.csv](../data/processed/audit/crime_category_mapping.csv)

## Key Cross-Source & Cross-Year Findings

1. **Total Cognizable IPC (`UP_SCRB` vs. `NCRB` District):**
   - `Total Cognizable Cases (IPC)` (`UP_SCRB`, 2010–2016) and `Total Cognizable IPC crimes` (`NCRB`, 2014–2022) are directly comparable and match 100% in all overlapping years (`2014 = 10,088`, `2015 = 9,514`, `2016 = 10,939`).
2. **District vs. Metropolitan City (`NCRB` 2020–2022):**
   - `Ghaziabad` (`area_type = district`) and `Ghaziabad (Metropolitan City)` (`area_type = city`) are **not comparable** (`14,704` vs. `9,860` total IPC crimes in 2022; `107` vs. `61` murders in 2022).
3. **Theft (`UP_SCRB` & `NCRB`):**
   - `Theft` (UP_SCRB 2014–2015, NCRB 2014–2016), `Total Theft` (UP_SCRB 2016), and `Theft (Total) (Col.92+Col.93)` (NCRB 2019–2022) measure total IPC theft; UP_SCRB 2016 (`4,520`) matches NCRB 2016 (`4,520`) identically.
4. **UP_SCRB `LL & SA` 2016 Scope Break:**
   - `Total Cognizable Cases (LL & SA)` in UP_SCRB 2014 (`141,299`) and 2015 (`192,634`) includes Motor Vehicles Act / petty local-law cases, whereas 2016 (`8,119`) excludes them and retroactively revises 2014 to `6,065` and 2015 to `7,512`. **Do not trend 2010–2015 against 2016.**
5. **IPC → BNS Transition (1 July 2024):**
   - Future 2024+ datasets under the Bharatiya Nyaya Sanhita (BNS) must not be merged with pre-July 2024 IPC categories without an official concordance mapping.

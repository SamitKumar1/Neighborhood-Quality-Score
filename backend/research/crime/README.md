# Ghaziabad Crime and Safety Research Package (`backend/research/crime/`)

## 1. Project Purpose
This research package provides an evidence-backed, reproducible dataset of official crime statistics for **Ghaziabad, Uttar Pradesh, India** for the **Neighbourhood Quality Score** project (evaluating Vasundhara, Vaishali, Indirapuram, Pratap Vihar, and Mohan Nagar).

## 2. Folder Structure
```text
backend/research/crime/
├── README.md
├── data/
│   ├── raw/
│   │   ├── ncrb/               # Official NCRB Crime in India Excel/PDFs (2014–2022 + mega_city)
│   │   ├── up_scrb/            # Official UP Police SCRB Crime in UP PDFs (2014, 2015, 2016)
│   │   ├── ghaziabad_police/   # Ghaziabad station directory HTML & RTI 2026 PDF
│   │   └── secondary_sources/  # Reserved for secondary mirrors (Dataful/data.gov.in gated)
│   ├── interim/
│   │   ├── extracted_text/     # Reserved for raw PDF text dumps
│   │   └── extracted_json/     # Raw JSON extractions from NCRB Excels & UP SCRB PDFs
│   └── processed/
│       ├── ghaziabad_crime_by_year.csv     # Main 1,255-row historical dataset
│       ├── ghaziabad_crime_sample.csv      # 29-row normalized sample (2020–2022)
│       ├── ghaziabad_police_stations.csv   # 25-station official metadata (no boundaries)
│       ├── source_differences.csv          # UP_SCRB vs NCRB cross-check (0 mismatches)
│       ├── flagged_cells.csv               # 2 rotated/unreadable UP_SCRB Table-8 entries
│       └── audit/
│           ├── crime_year_coverage.csv
│           ├── crime_category_mapping.csv
│           └── crime_validation_summary.csv
├── scripts/                    # Reproducible extraction, inspection & audit scripts
└── docs/                       # Research reports, data dictionary, sources & V1 decision
```

## 3. Main Processed Dataset & Source Datasets
- **Main dataset:** [ghaziabad_crime_by_year.csv](data/processed/ghaziabad_crime_by_year.csv) (`1,255` rows; `year`, `source`, `area_type`, `area_name`, `crime_head`, `cases_registered`, `report_name`, `page_number`).
- **UP Police SCRB (`UP_SCRB`):** *Crime in Uttar Pradesh* 2014, 2015, 2016 PDFs (`2010–2016` District IPC & LL&SA totals, Property, Public Tranquillity).
- **NCRB (`NCRB`):** *Crime in India* District-wise IPC Excel tables (`2014–2022`) and Metropolitan-City Table 1B.1 (`2020–2022`) & Table 1B.4 (`2022`).

## 4. How to Run Extraction and Audit Scripts
Run all scripts from the repository root (`/Users/samitkumar/Desktop/Neighborhood-Quality-Score`):

```bash
# Inspect raw NCRB workbooks and crime heads
python3 backend/research/crime/scripts/inspect_ncrb_excel.py
python3 backend/research/crime/scripts/inspect_crime_categories.py
python3 backend/research/crime/scripts/extract_crime_pdf.py

# Validate processed sample and police station metadata
python3 backend/research/crime/scripts/validate_crime_dataset.py

# Run the final audit on ghaziabad_crime_by_year.csv
python3 backend/research/crime/scripts/run_final_audit.py

# Re-run full extraction (only if raw files are updated)
python3 backend/research/crime/scripts/extract_ncrb_all_years.py
python3 backend/research/crime/scripts/extract_up_scrb_and_merge.py
```

## 5. Research Documentation
- [docs/crime_source_report.md](docs/crime_source_report.md) — Official and secondary sources investigated.
- [docs/crime_historical_coverage.md](docs/crime_historical_coverage.md) — Year-wise coverage and IPC-to-BNS transition.
- [docs/crime_geographic_resolution.md](docs/crime_geographic_resolution.md) — District vs. city vs. station resolution & locality mapping.
- [docs/crime_data_quality.md](docs/crime_data_quality.md) — Data quality, PDF extraction issues, and NCRB header anomalies.
- [docs/crime_final_audit.md](docs/crime_final_audit.md) — Final dataset audit & V1 recommendation.
- [docs/crime_category_mapping.md](docs/crime_category_mapping.md) — Cross-source crime head comparability rules.
- [docs/data_dictionary.md](docs/data_dictionary.md) — Column definitions for the main dataset.
- [docs/sources.md](docs/sources.md) & [docs/decisions.md](docs/decisions.md) — Full provenance and frozen V1 decision.

## 6. Geographic-Resolution Limitations (Frozen V1 Decision)
Crime statistics are defensible **only as Ghaziabad district-level or metropolitan-city-level context**. Police-station-level crime counts and verified jurisdiction boundary polygons are not publicly available. **Do not** distribute district/city totals across Vasundhara, Vaishali, Indirapuram, Pratap Vihar, or Mohan Nagar, and **never** merge `district` and `city` rows.

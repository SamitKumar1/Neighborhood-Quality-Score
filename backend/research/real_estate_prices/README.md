# Historical Real Estate Price Research (`backend/research/real_estate_prices/`)

## 1. Objective
Investigate, validate, and structure historical locality-level real-estate price data for the five Ghaziabad V1 pilot localities (**Vasundhara**, **Vaishali**, **Indirapuram**, **Pratap Vihar**, **Mohan Nagar**) to assess feasibility for the separate **Real Estate Growth Outlook** ML component.

## 2. Folder Structure
```text
backend/research/real_estate_prices/
├── README.md
├── data/
│   ├── raw/{99acres,magicbricks,housing_com,up_circle_rates,nhb_residex,rbi_hpi,kaggle_experimental}/
│   ├── interim/
│   └── processed/
│       ├── locality_price_sample.csv         # Header-only (awaiting verified manual/API exports)
│       ├── locality_price_extended.csv       # Extended metadata schema (header-only)
│       ├── market_benchmark_series.csv       # NHB RESIDEX / RBI HPI schema (header-only)
│       ├── circle_rate_series.csv            # UP Circle Rates schema (header-only)
│       ├── quarterly_coverage_matrix.csv     # 5-locality x 6-source quarter counts
│       ├── source_probe_summary.csv          # Technical HTTP/WAF probe log
│       └── data_quality_report.csv           # Schema & validation report
├── scripts/
│   ├── inspect_price_sources.py
│   ├── normalize_price_data.py
│   ├── detect_duplicate_listings.py
│   ├── aggregate_quarterly_prices.py
│   ├── validate_price_dataset.py
│   └── final_price_data_audit.py
└── docs/
    ├── price_data_final_audit.md
    ├── price_data_source_register.md
    ├── historical_price_data_availability.md
    └── price_data_technical_findings.md
```

## 3. Execution Instructions
Run from the repository root (`Neighborhood-Quality-Score/`):
```bash
backend/venv/bin/python backend/research/real_estate_prices/scripts/inspect_price_sources.py
backend/venv/bin/python backend/research/real_estate_prices/scripts/normalize_price_data.py
backend/venv/bin/python backend/research/real_estate_prices/scripts/detect_duplicate_listings.py
backend/venv/bin/python backend/research/real_estate_prices/scripts/aggregate_quarterly_prices.py
backend/venv/bin/python backend/research/real_estate_prices/scripts/validate_price_dataset.py
backend/venv/bin/python backend/research/real_estate_prices/scripts/final_price_data_audit.py
```

## 4. Key Findings & Rules
- **Strict Separation:** Asking prices (`99acres`, `Magicbricks`, `Housing.com`), government minimum valuations (`UP Circle Rates`), housing price indices (`NHB RESIDEX`, `RBI HPI`), and `experimental_only` datasets (`Kaggle`) are never mixed.
- **Current Local Numeric Status:** `0` verified historical quarterly rows are populated locally yet (header-only CSVs preserved intentionally rather than fabricating values).
- **Next Step:** Download **NHB RESIDEX (Ghaziabad)** & **RBI HPI (Ghaziabad/Delhi)** Excel exports, download **Ghaziabad SRO Circle Rate PDFs**, and manually compile quarterly **Magicbricks PropIndex / 99acres** figures into `data/interim/` for ingestion.

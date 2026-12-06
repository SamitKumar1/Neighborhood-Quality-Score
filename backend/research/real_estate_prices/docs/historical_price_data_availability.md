# Historical Price Data Availability (Task 2.8)

**Investigation Date:** `2026-12-06`  
**Output Matrix:** `data/processed/quarterly_coverage_matrix.csv`

---

## 1. Five-Locality Coverage Matrix

| Locality | 99acres | Magicbricks | Housing.com | Circle rate | NHB RESIDEX | RBI HPI |
|---|---|---|---|---|---|---|
| **Vasundhara** | **Verified numeric data (`20` quarters `2022-Q1`–`2026-Q4`, Flat & Builder Floor)** | Investigated but not located *(PropIndex excludes Ghaziabad)* | Access restricted *(SSL/connection failure)* | City/district benchmark only *(scanned SRO PDFs downloaded)* | City/district benchmark only *(Ghaziabad 31Q `HPI@Assessment`, 26Q `HPI@Market`)* | City/district benchmark only *(Delhi 61Q `2010-11=100`; `2022-23=100` BOE reset)* |
| **Vaishali** | **Verified numeric data (`20` quarters `2022-Q1`–`2026-Q4`, Flat & Builder Floor)** | Investigated but not located *(PropIndex excludes Ghaziabad)* | Access restricted *(SSL/connection failure)* | City/district benchmark only *(scanned SRO PDFs downloaded)* | City/district benchmark only *(Ghaziabad 31Q / 26Q)* | City/district benchmark only *(Delhi 61Q)* |
| **Indirapuram** | **Verified numeric data (`20` quarters `2022-Q1`–`2026-Q4`, Flat & Builder Floor)** | Current-only / % QoQ-YoY *(Sept 2024 sample PDF only)* | Access restricted *(SSL/connection failure)* | City/district benchmark only *(scanned SRO PDFs downloaded)* | City/district benchmark only *(Ghaziabad 31Q / 26Q)* | City/district benchmark only *(Delhi 61Q)* |
| **Pratap Vihar** | **Verified numeric data (`18` unique quarters `2022-Q1`–`2026-Q4`: `17` Flat, `11` Builder Floor)** | Investigated but not located | Access restricted *(SSL/connection failure)* | City/district benchmark only *(scanned SRO PDFs downloaded)* | City/district benchmark only *(Ghaziabad 31Q / 26Q)* | City/district benchmark only *(Delhi 61Q)* |
| **Mohan Nagar** | **Verified numeric data (`17` unique quarters `2022-Q1`–`2026-Q4`: `17` Flat, `2` Builder Floor)** | Investigated but not located | Access restricted *(SSL/connection failure)* | City/district benchmark only *(scanned SRO PDFs downloaded)* | City/district benchmark only *(Ghaziabad 31Q / 26Q)* | City/district benchmark only *(Delhi 61Q)* |

---

## 2. Per-Locality Numeric Status (`locality_price_sample.csv` — `167` rows)

- **Vasundhara (`40` rows):** `20` quarters `Flat/Apartment` (`₹4,800–₹11,300/sqft`) + `20` quarters `Builder Floor` (`₹4,550–₹9,250/sqft`); UP Govt 1Y registered tx avg `₹8,362/sqft` (`429` tx).
- **Vaishali (`40` rows):** `20` quarters `Flat/Apartment` (`₹5,800–₹11,650/sqft`) + `20` quarters `Builder Floor` (`₹5,250–₹10,000/sqft`); UP Govt 1Y registered tx avg `₹8,426/sqft` (`561` tx).
- **Indirapuram (`40` rows):** `20` quarters `Flat/Apartment` (`₹5,000–₹10,900/sqft`) + `20` quarters `Builder Floor` (`₹4,900–₹9,800/sqft`); UP Govt 1Y registered tx avg `₹8,449/sqft` (`183` tx).
- **Pratap Vihar (`28` rows, `18` unique quarters):** `17` quarters `Flat/Apartment` (`₹3,250–₹10,000/sqft`; missing `2023-Q4`, `2024-Q1`, `2025-Q4`) + `11` quarters `Builder Floor` (`₹3,550–₹7,450/sqft`); UP Govt 1Y registered tx avg `₹6,819/sqft` (`249` tx).
- **Mohan Nagar (`19` rows, `17` unique quarters):** `17` quarters `Flat/Apartment` (`₹4,600–₹10,800/sqft`; missing `2023-Q4`, `2024-Q1`, `2025-Q4`) + `2` quarters `Builder Floor` (`2022-Q1`–`2022-Q2`); UP Govt 1Y registered tx avg `₹5,050/sqft` (`18` tx).
- **Official Market Benchmarks (`market_benchmark_series.csv`):** **`118` rows** (`31` quarters NHB RESIDEX `HPI@Assessment` Ghaziabad `2018-Q2`–`2025-Q4`; `26` quarters NHB RESIDEX `HPI@Market` Ghaziabad `2018-Q2`–`2024-Q3`; `61` quarters RBI HPI `2010-11=100` Delhi `2010-Q2`–`2025-Q1`).
- **Circle Rates (`circle_rate_series.csv`):** `0` extracted rows (`ghaziabad_2024_effective_sro1.pdf`, `ghaziabad_2025_amendment_sro1.pdf`, `ghaziabad_2025_amendment_sro2.pdf` are scanned image PDFs requiring Hindi OCR).

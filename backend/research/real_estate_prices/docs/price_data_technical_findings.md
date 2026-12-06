# Price Data Technical Findings (Task 2.8)

## 1. Access, APIs & Formats
- **Property Portals (99acres, Magicbricks, Housing.com):** None provide a public REST API or bulk CSV/JSON download for historical locality prices. Charts are frontend-rendered; Magicbricks PropIndex also publishes quarterly PDF reports.
- **Official Benchmarks (NHB RESIDEX, RBI HPI):** Both provide interactive web portals with **Excel (`.xlsx`) / CSV** export (`residex.nhbonline.org.in` and `data.rbi.org.in/DBIE/`).
- **UP Circle Rates (`igrsup.gov.in`, `ghaziabad.nic.in`):** `igrsup.gov.in` evaluation search is **CAPTCHA-gated**; `ghaziabad.nic.in` hosts **PDF** schedules by Sub-Registrar Office (SRO).
- **Offline Sandbox Probe (`inspect_price_sources.py`):** Recorded `ConnectionError` for all 9 probed URLs in the network-restricted sandbox (`data/processed/source_probe_summary.csv`).

## 2. Price-Unit & Area-Basis Normalization
- Portals report **`₹/sq ft`** (often mixing super built-up area for apartments and built-up/plot area for builder floors/plots).
- UP Circle Rates report **`₹/sq m`** (plots) and sometimes **`₹/sq yd`** (flats/floors).
- Conversion implemented in `normalize_price_data.py`:
  $$\text{₹/sq ft} = \frac{\text{₹/sq m}}{10.7639}$$
- **Strict rule:** Total listing prices are never converted to `₹/sq ft` if area is missing, and carpet vs. super built-up area are never mixed without an explicit `area_basis` column.

## 3. Duplicate Listing Rules (`detect_duplicate_listings.py`)
- Deduplication requires a verified composite key: `(source, listing_id)` when `listing_id` is present, or `(source, locality, project_name, property_type, bedroom_count, area_sqft, area_basis, listing_date, source_url)`.
- Two listings are **never** deduplicated solely because their price and area look similar.

## 4. Quarterly Aggregation & ML Readiness Assessment
- **Aggregation feasibility:** `aggregate_quarterly_prices.py` maps verified dates to `YYYY-Q1`..`YYYY-Q4`, keeps `(source, locality, property_type)` separate, and computes both **mean** and **median** (preferring median against listing outliers). Missing quarters are never interpolated in raw/processed tables.
- **Can a defensible locality-level ML target be created today?** **No.**
  1. `0` verified historical quarterly numeric rows exist locally today.
  2. Even with 20 quarters across 5 localities (`5 × 20 = 100` locality-quarters), sample size is small, `Pratap Vihar` and `Mohan Nagar` have sparser portal coverage, and portal asking prices carry asking-vs-transaction bias.
  3. **Recommended ML framing:** Compile verified quarterly series for `Vasundhara`, `Vaishali`, and `Indirapuram` (plus `Pratap Vihar` / `Mohan Nagar` where available) from Magicbricks PropIndex PDFs + 99acres, align with **NHB RESIDEX (Ghaziabad)** and **RBI HPI (Ghaziabad 2022-23 / Delhi 2010-11)** as macro market-context controls, and keep **UP Circle Rates** as a separate floor benchmark.

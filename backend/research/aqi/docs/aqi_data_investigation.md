# AQI Data Investigation

**Status:** Ready / Verified  
**Scope:** Real-time `data.gov.in` CPCB AQI API & CPCB historical exports for Ghaziabad, Uttar Pradesh, India.

---

## 1. Real-Time API Investigation (`data.gov.in`)

### Observed Facts
- **Endpoint:** `https://api.data.gov.in/resource/3b01bcb8-0b14-4abf-b6f2-c1bfd384ba69`
- **WAF / `User-Agent` behavior:** Requests using the default `python-requests` `User-Agent` time out (`ReadTimeout` even at 45s). Passing a standard browser header (`User-Agent: Mozilla/5.0`) returns `HTTP 200` in ~1–3 seconds (verified in [fetch_aqi_data.py](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/backend/research/aqi/scripts/fetch_aqi_data.py) and [test_aqi_formats.py](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/backend/research/aqi/archive/test_aqi_formats.py)).
- **Snapshot-only behavior:** Testing `filters[last_update]` in [test_aqi_history.py](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/backend/research/aqi/archive/test_aqi_history.py) confirmed the API only serves the **current hourly snapshot**:
  - Filtering for an earlier hour (`01-12-2026 11:00:00` once the feed rolled to `12:00:00`) and past years (`2025`, `2024`, `2023`) returned `Total: 0`.
- **Supported formats:** `json` (`29,712` bytes), `csv` (`7,703` bytes), and `xml` (`24,108` bytes) all return `HTTP 200` with `63` records for Ghaziabad.
  - JSON uses `min_value`, `max_value`, `avg_value`.
  - CSV uses `pollutant_min`, `pollutant_max`, `pollutant_avg`.
- **Pagination & duplicates:** Paginating with `limit=10` across `offset=0..60` returned `63` records across `7` pages, containing `9` exact duplicate `(station, pollutant_id, last_update)` pairs (`54` unique records). Verified in [verify_duplicate_records.py](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/backend/research/aqi/archive/verify_duplicate_records.py).

### Decisions
- Use the `data.gov.in` API only for **live / current-hour** AQI ingestion, not historical backfills.
- Always include a non-default `User-Agent` header and deduplicate on `(station, pollutant_id, last_update)`.

---

## 2. Historical Data Retrieval

### Observed Facts
- Because `data.gov.in` does not retain historical snapshots, historical data was retrieved from CPCB exports:
  1. **National monthly peak AQI table:** `raw/cpcb_national_historical.csv` (`160` rows nationwide), from which `16` Ghaziabad monthly-max rows (`2022-10-28` to `2026-01-18`) were extracted into `processed/cpcb_ghaziabad_historical.csv` via [extract_ghaziabad_history.py](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/backend/research/aqi/scripts/extract_ghaziabad_history.py).
  2. **Station-level 24H daily exports (`2021`–`2026`):** `29` CSV files placed under `raw/historical/24H/<year>/`, consolidated into `processed/historical_24h_consolidated.csv` (`9,722` rows across `9` stations) via [validate_and_consolidate.py](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/backend/research/aqi/scripts/validate_and_consolidate.py).
  3. **Station-level 1H hourly sample (`2022` Vasundhara):** `raw/historical/1H/2022/vasundhara.csv` (`8,760` rows), compared against `24H/2022/vasundhara.csv` (`365` rows) in [compare_aqi_frequencies.py](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/backend/research/aqi/scripts/compare_aqi_frequencies.py), showing correlation `0.999357` (`PM2.5`) and `0.999401` (`PM10`) for days with `>= 18` hourly observations.

### Pending Verification
- Confirm whether `1H` or `8H` historical exports are needed for CO and Ozone (see [aqi_methodology.md](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/backend/research/aqi/docs/aqi_methodology.md)).

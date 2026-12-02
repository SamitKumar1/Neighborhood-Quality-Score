# AQI Data Quality Report

**Status:** Mostly Ready / Verified against `processed/historical_24h_validation_report.csv` and `processed/historical_24h_consolidated.csv`.

---

## 1. Real-Time API Snapshot (`aqi_all_records.json`)

### Observed Facts
- **Duplicates:** `9` exact duplicate `(station, pollutant_id, last_update)` pairs out of `63` records (`54` unique). All `9` pairs are 100% identical across all fields.
- **Missing values (`63` raw records):** `0` missing for `station`, `last_update`, `latitude`, `longitude`, `pollutant_id`; `7` missing (`NA`) each for `min_value`, `max_value`, `avg_value`.
- **Timestamps:** `63 / 63` valid (`%d-%m-%Y %H:%M:%S`).

---

## 2. Consolidated 24H Historical Dataset (`9,722` rows, `29` files)

### Observed Facts
- **Invalid timestamps:** `0` across all `29` files (`2021-01-01` to `2026-11-30`).
- **Duplicate timestamps:** `0` within-file duplicates and `0` cross-file `(station_id, date)` duplicates.
- **Negative values:** `0` across all numeric pollutant/meteorological columns in all `29` files.
- **2021–2025 coverage:** `100.0%` date coverage (`365` days/year, `366` in `2024`) for all 4 core stations (`Indirapuram`, `Loni`, `Sanjay Nagar`, `Vasundhara`).
- **2026 coverage (through `2026-11-30`):**
  - `Indirapuram`, `Loni`, `Sanjay Nagar`, `Vasundhara`, `Govindpuram`, `Ved Vihar-Loni`, `Wave City`: `334` rows (`91.51%` of full year).
  - `New Tehsil-Loni`: `61` rows (`2026-10-01` to `2026-11-30`).
  - `Dasna Dehat`: `19` rows (`2026-11-12` to `2026-11-30`).

### Key Pollutant Missingness (`historical_24h_consolidated.csv`)

| Pollutant | Missing Count | Missing % | Notable Station Gaps |
| :--- | ---: | ---: | :--- |
| `PM2.5 (µg/m³)` | `594` | `6.11%` | 2026 `Wave City` (`259`), `Ved Vihar-Loni` (`123`), `Govindpuram` (`119`) |
| `PM10 (µg/m³)` | `593` | `6.10%` | 2026 `Wave City` (`259`), `Ved Vihar-Loni` (`122`), `Govindpuram` (`119`) |
| `NO2 (µg/m³)` | `591` | `6.08%` | 2026 `Wave City` (`207`), `Ved Vihar-Loni` (`151`), `Govindpuram` (`122`) |
| `SO2 (µg/m³)` | `547` | `5.63%` | 2026 `Wave City` (`205`), `Ved Vihar-Loni` (`121`), `Govindpuram` (`119`) |
| `CO (mg/m³)` | `946` | `9.73%` | 2021 `Loni` (`169`), 2022 `Sanjay Nagar` (`168`), 2026 `Wave City` (`210`) |
| `Ozone (µg/m³)` | `591` | `6.08%` | 2026 `Wave City` (`205`), `Ved Vihar-Loni` (`121`), `Govindpuram` (`119`) |
| `NH3 (µg/m³)` | `788` | `8.11%` | 2026 `Wave City` (`334` — 100% missing), `Ved Vihar-Loni` (`153`), `Govindpuram` (`136`) |

---

## 3. Known Limitations

- **No imputation performed:** Missing values are preserved as `NaN` in `historical_24h_consolidated.csv`.
- **2026 new stations are sparse:** `Wave City`, `Govindpuram`, `Ved Vihar-Loni`, `New Tehsil-Loni`, and `Dasna Dehat` have either partial-year coverage or 35%–100% missing pollutant readings in 2026. Multi-year trend baselines should rely on the 4 core 2021–2026 stations (`Indirapuram`, `Loni`, `Sanjay Nagar`, `Vasundhara`).
- **24H vs 1H discrepancy:** In 2022 Vasundhara (`>= 18` hourly readings/day), `CPCB_24H` vs `Calculated_1H` had mean absolute difference `1.18` µg/m³ (`PM2.5`) and `2.48` µg/m³ (`PM10`), with max diffs of `17.33` and `27.68` µg/m³.

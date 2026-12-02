# AQI Methodology (Draft)

**Status:** Needs methodology verification  
**Note:** No AQI values have been computed yet (`AQI` in `processed/aqi_final_sample.csv` is intentionally `NA`).

---

## 1. Observed Facts

- The `historical_24h_consolidated.csv` dataset provides daily (`24H`) averages for `PM2.5`, `PM10`, `NO2`, `SO2`, `CO`, `Ozone`, and `NH3`.
- In [compare_aqi_frequencies.py](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/backend/research/aqi/scripts/compare_aqi_frequencies.py), `24H` `PM2.5` and `PM10` match `1H` daily averages (`count >= 18`) with correlation `> 0.9993`.

---

## 2. Assumptions / Target Rules (To Be Verified)

- Under CPCB National Air Quality Index (NAQI) rules:
  - AQI is the **maximum** sub-index among available pollutants.
  - At least **3 pollutants** must be available, with **at least one** being `PM2.5` or `PM10`.
  - `PM2.5`, `PM10`, `NO2`, `SO2`, `NH3` use 24-hour averages, whereas `CO` and `Ozone` officially use **8-hour** rolling maximums.

---

## 3. Pending Verification

- [ ] **Verify CPCB 24H export aggregation semantics for `CO` and `Ozone`:** Confirm whether CPCB's `24H` export reports a 24-hour mean or max-8-hour value for `CO` and `Ozone`, before deciding whether those two fields in `historical_24h_consolidated.csv` can be used directly in AQI sub-index calculation.
- [ ] **Define fallback behavior** when a station has `< 3` valid pollutants or lacks both `PM2.5` and `PM10` on a given day (notably `Wave City` and `Govindpuram` in 2026).

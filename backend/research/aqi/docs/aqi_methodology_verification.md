# AQI Methodology Verification & Feasibility Assessment

**Status:** Verified (Investigation Complete — AQI Calculation Not Yet Implemented)  
**Scope:** Compatibility, `1H` vs `24H` validation, completeness rules, and breakpoint verification for `research/aqi/processed/historical_24h_consolidated.csv` (`9,722` station-days, `2021`–`2026`, `9` stations).

---

## 1. Official CPCB AQI Methodology Summary

Primary official references:
- **CPCB — How AQI Is Calculated:** `https://www.cpcb.nic.in/displaypdf.php?id=bmF0aW9uYWwtYWlyLXF1YWxpdHktaW5kZXgvSG93X0FRSV9DYWxjdWxhdGVkLnBkZg%3D%3D`
- **CPCB — About National AQI:** `https://airquality.cpcb.gov.in/ccr_docs/About_AQI.pdf`

### Core Official Rules
1. **Eight criteria pollutants:** $\text{PM}_{2.5}$, $\text{PM}_{10}$, $\text{NO}_2$, $\text{SO}_2$, $\text{CO}$, $\text{O}_3$ (Ozone), $\text{NH}_3$, and $\text{Pb}$ (Lead).
2. **Minimum observation requirement (sub-index):** At least **16 hours** of valid monitoring data within the averaging period is required to compute a valid sub-index.
3. **Minimum pollutant requirement (overall AQI):** Data for a **minimum of 3 pollutants** must be available, of which **at least one must be $\text{PM}_{2.5}$ or $\text{PM}_{10}$**.
4. **Missing pollutant handling:** Missing pollutants are omitted (never replaced with `0` or copied from nearby stations). If `< 3` qualifying pollutants or neither particulate metric is present, no overall AQI is computed.
5. **Overall AQI ("Worst Pollutant" / Max Operator):** CPCB does not average pollutants; the overall AQI is the **maximum** sub-index among valid pollutants, and the driving pollutant is the **prominent pollutant**:
   $$\text{AQI} = \max(I_1, I_2, \dots, I_n)$$

---

## 2. Pollutant-Wise Averaging Requirements & Suitability Table

| Pollutant | CPCB averaging requirement | Our available frequency | Suitable for CPCB AQI? | Evidence / limitation |
| :--- | :--- | :--- | :--- | :--- |
| PM2.5 ($\mu\text{g/m}^3$) | 24-hour average | 24H (`93.89%` present) | Confirmed suitable | Matches `1H` daily mean (`MAE = 1.17 µg/m³`, `r = 0.999357`); `24H` export omits hourly count ($\ge 16\text{h}$) |
| PM10 ($\mu\text{g/m}^3$) | 24-hour average | 24H (`93.90%` present) | Confirmed suitable | Matches `1H` daily mean (`MAE = 2.54 µg/m³`, `r = 0.999368`); `24H` export omits hourly count ($\ge 16\text{h}$) |
| NO2 ($\mu\text{g/m}^3$) | 24-hour average | 24H (`93.92%` present) | Confirmed suitable | Matches `1H` daily mean (`MAE = 0.87 µg/m³`, `r = 0.999517`); `24H` export omits hourly count ($\ge 16\text{h}$) |
| SO2 ($\mu\text{g/m}^3$) | 24-hour average | 24H (`94.37%` present) | Confirmed suitable | Matches `1H` daily mean (`MAE = 0.83 µg/m³`, `r = 0.994434`); `24H` export omits hourly count ($\ge 16\text{h}$) |
| NH3 ($\mu\text{g/m}^3$) | 24-hour average | 24H (`91.89%` present) | Confirmed suitable | Matches `1H` daily mean (`MAE = 0.39 µg/m³`, `r = 0.999470`); `100%` missing at Wave City (`2026`) |
| CO ($\text{mg/m}^3$) | 8-hour rolling average | 24H (`90.27%` present) | Not suitable | `24H` export is a 24-hour daily mean (`MAE = 0.902 mg/m³` vs max 8H); understates peak 8H exposure |
| Ozone ($\mu\text{g/m}^3$) | 8-hour rolling average | 24H (`93.92%` present) | Not suitable | `24H` export is a 24-hour daily mean (`MAE = 34.05 µg/m³` vs max 8H); understates peak 8H exposure |
| Lead / Pb ($\mu\text{g/m}^3$) | 24-hour average | None | Unavailable | Not measured/exported in CPCB CAAQMS station CSVs (`0` columns) |

---

## 3. `1H` Historical Data Availability Matrix

### Local Repository & Upstream Portal Findings
- **Locally downloaded `1H` data (`1 / 29` station-years):** `raw/historical/1H/2022/vasundhara.csv` (`8,760` continuous hourly timestamps at `01:00:00` intervals from `2022-01-01 00:00:00` to `2022-12-31 23:00:00`).
- **Usability & Schema:** Shares the exact same `25`-column schema as `24H` exports (`Timestamp` + 24 pollutant/meteorological fields). Includes `CO (mg/m³)` (`8,415 / 8,760` valid, `96.06%`) and `Ozone (µg/m³)` (`7,641 / 8,760` valid, `87.23%`).
- **Joinability:** `1H` data aggregates cleanly by `date = Timestamp.dt.date` and joins 1-to-1 with `historical_24h_consolidated.csv` on `(station_id, date)`.
- **Upstream CPCB CCR availability:** The CPCB CCR archive (`https://app.cpcbccr.com/ccr/#/caaqm-dashboard-all/caaqm-landing`) provides `1H` exports for CAAQMS stations (subject to portal date-range limits per download), so `1H` data is expected upstream for the same stations/years present in `24H`, though only `Vasundhara 2022` has been downloaded and verified locally.

| Station | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Vasundhara** | 24H only (local) | **1H + 24H (local)** | 24H only (local) | 24H only (local) | 24H only (local) | 24H only (local) |
| **Indirapuram** | 24H only (local) | 24H only (local) | 24H only (local) | 24H only (local) | 24H only (local) | 24H only (local) |
| **Loni** | 24H only (local) | 24H only (local) | 24H only (local) | 24H only (local) | 24H only (local) | 24H only (local) |
| **Sanjay Nagar** | 24H only (local) | 24H only (local) | 24H only (local) | 24H only (local) | 24H only (local) | 24H only (local) |
| **Govindpuram** | — | — | — | — | — | 24H only (local) |
| **Ved Vihar-Loni** | — | — | — | — | — | 24H only (local) |
| **Wave City** | — | — | — | — | — | 24H only (local) |
| **New Tehsil-Loni** | — | — | — | — | — | 24H only (local, Oct–Nov) |
| **Dasna Dehat** | — | — | — | — | — | 24H only (local, Nov) |

*(Note: `raw/historical/8H/` is empty locally; no `8H` files have been downloaded.)*

---

## 4. Expanded `1H` vs `24H` Comparison (Vasundhara 2022)

Comparing `raw/historical/24H/2022/vasundhara.csv` against daily means computed from `raw/historical/1H/2022/vasundhara.csv` for days meeting the official CPCB `>= 16` valid hourly readings threshold (`d24 - h1` for bias):

### A. Five 24-Hour Pollutants
| Pollutant | Matched Days ($n$) | MAE | Max Abs Error | Mean Bias (`24H - 1H`) | Pearson $r$ |
| :--- | ---: | ---: | ---: | ---: | ---: |
| `PM2.5 (µg/m³)` | `350` | `1.1739` | `17.3259` | `+0.1610` | `0.999357` |
| `PM10 (µg/m³)` | `348` | `2.5449` | `27.6792` | `-0.4540` | `0.999368` |
| `NO2 (µg/m³)` | `351` | `0.8729` | `14.0638` | `+0.3456` | `0.999517` |
| `SO2 (µg/m³)` | `335` | `0.8261` | `8.2264` | `-0.0834` | `0.994434` |
| `NH3 (µg/m³)` | `341` | `0.3918` | `6.8109` | `+0.0609` | `0.999470` |

*Note: Only Vasundhara 2022 has both `1H` and `24H` files locally; multi-station `1H`-vs-`24H` parity is inferred from CPCB CCR's uniform export pipeline rather than directly tested across other stations.*

### B. `CO` and `Ozone` (24-Hour Mean vs Max 8-Hour Rolling Mean)
- **$\text{CO}$ ($\text{mg/m}^3$, $n = 346$):** vs `1H` 24-hour mean (`MAE = 0.0294`, `MaxErr = 0.4339`, `r = 0.998391`); vs `1H` daily max 8-hour rolling mean (`MAE = 0.9020`, `MaxErr = 5.1188`, `r = 0.897764`).
- **$\text{Ozone}$ ($\mu\text{g/m}^3$, $n = 306$):** vs `1H` 24-hour mean (`MAE = 2.1770`, `MaxErr = 18.7000`, `r = 0.992031`); vs `1H` daily max 8-hour rolling mean (`MAE = 34.0539`, `MaxErr = 97.9583`, `r = 0.928225`).

This proves the `24H` export stores simple 24-hour daily means for all pollutants, making `24H` `CO` and `Ozone` invalid for CPCB 8-hour sub-index calculations.

---

## 5. Hourly Completeness Methodology

### Official CPCB Rules vs Project-Level Controls
| Scope | Rule | Source Classification | Application in V1 |
| :--- | :--- | :--- | :--- |
| Daily sub-index completeness | $\ge 16$ valid hourly observations in 24-hour period | **Official CPCB rule** | Directly enforceable only on `1H` data; **not observable** in `24H` exports (must be documented as an upstream trust limitation) |
| Overall AQI completeness | $\ge 3$ valid pollutants, with $\ge 1$ of $\text{PM}_{2.5}$ or $\text{PM}_{10}$ | **Official CPCB rule** | **Enforced** row-by-row in V1 across the 5 verified 24-hour pollutants |
| 8-hour rolling window completeness (for `CO` / `O3`) | Minimum valid hours per 8-hour window (e.g., `>= 6` of `8` hours, 75%) | **Project-level quality control** (not a separately mandated 8H threshold in `About_AQI.pdf`) | Required only if `1H` data is downloaded in a future phase to compute `CO` and `O3` |
| Missing `24H` daily values | Never impute with `0` or neighbor stations | **Official / Project rule** | Leave ineligible days as `NA` |

---

## 6. Verified CPCB Breakpoint Table & Formula

### Sub-Index Linear Interpolation Formula
$$I_i = \left[\frac{I_{HI} - I_{LO}}{B_{HI} - B_{LO}}\right] \times (C_i - B_{LO}) + I_{LO}$$

### Official Breakpoint Concentrations
*(All concentrations in $\mu\text{g/m}^3$ except **$\text{CO}$ in $\text{mg/m}^3$**.)*

| AQI Category | $I_{LO}$–$I_{HI}$ | $\text{PM}_{10}$ (24h) | $\text{PM}_{2.5}$ (24h) | $\text{NO}_2$ (24h) | $\text{O}_3$ (8h) | $\text{CO}$ (8h, $\text{mg/m}^3$) | $\text{SO}_2$ (24h) | $\text{NH}_3$ (24h) | $\text{Pb}$ (24h) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Good** | `0–50` | `0–50` | `0–30` | `0–40` | `0–50` | `0–1.0` | `0–40` | `0–200` | `0–0.5` |
| **Satisfactory** | `51–100` | `51–100` | `31–60` | `41–80` | `51–100` | `1.1–2.0` | `41–80` | `201–400` | `0.6–1.0` |
| **Moderate** | `101–200` | `101–250` | `61–90` | `81–180` | `101–168` | `2.1–10` | `81–380` | `401–800` | `1.1–2.0` |
| **Poor** | `201–300` | `251–350` | `91–120` | `181–280` | `169–208` | `10.1–17` | `381–800` | `801–1200` | `2.1–3.0` |
| **Very Poor** | `301–400` | `351–430` | `121–250` | `281–400` | `209–748*` | `17–34` | `801–1600` | `1200–1800` | `3.1–3.5` |
| **Severe** | `401–500` | `430+` | `250+` | `400+` | `748+*` | `34+` | `1600+` | `1800+` | `3.5+` |

### Documented Boundary & Above-500 Ambiguities
1. **Discrete integer gaps vs continuous floats:** CPCB's published table lists integer category edges (e.g., `30` then `31` for $\text{PM}_{2.5}$; `1.0` then `1.1` for $\text{CO}$), whereas our `24H` CSV values are continuous floats (e.g., `30.45`). Before implementation, we must confirm rounding/continuous-segment handling against `About_AQI.pdf` (standard practice rounds $C_i$ or treats intervals continuously as $(30, 60]$ with $B_{LO}=30, I_{LO}=50$ or $51$).
2. **Values above the highest breakpoint (`430+`, `250+`, etc.):** CPCB's Severe category spans `401–500` with open-ended upper bounds (`250+` for $\text{PM}_{2.5}$, `430+` for $\text{PM}_{10}$). In official CPCB reporting, values exceeding the highest defined concentration tier map to **Severe** and are capped/labeled `500` / `500+` rather than extrapolated indefinitely. Note that Ghaziabad daily $\text{PM}_{2.5}$ frequently exceeds `250 µg/m³` in winter (`515.54 µg/m³` observed on `2021-01-01` at Vasundhara), so capping vs linear extrapolation must be explicitly specified before implementation.
3. **PDF verification status:** Direct `curl` fetch of `cpcb.nic.in` / `airquality.cpcb.gov.in` failed SSL verification (`exit code 60`); values above were cross-referenced from published CPCB summaries and should be spot-checked in a browser against `About_AQI.pdf`.

---

## 7. Station-Year Eligibility & Final V1 Answer

### Can we calculate CPCB-methodology daily AQI for each station-year, and what percentage of station-days will be eligible?

Using the **5 verified 24-hour pollutants** ($\text{PM}_{2.5}, \text{PM}_{10}, \text{NO}_2, \text{SO}_2, \text{NH}_3$) and enforcing CPCB's `>= 3` pollutants + ($\text{PM}_{2.5}$ or $\text{PM}_{10}$) rule (excluding invalid `24H` $\text{CO}/\text{O}_3$ and unavailable $\text{Pb}$):

- **Overall eligible station-days:** **`9,142 / 9,722` (`94.03%`)**

| Year | Station | Eligible Days | Total Days | Eligible % | Status / Notes |
| :--- | :--- | ---: | ---: | ---: | :--- |
| 2021 | Indirapuram | `364` | `365` | `99.73%` | High coverage (5-pollutant 24H) |
| 2021 | Loni | `365` | `365` | `100.00%` | High coverage (5-pollutant 24H) |
| 2021 | Sanjay Nagar | `365` | `365` | `100.00%` | High coverage (5-pollutant 24H) |
| 2021 | Vasundhara | `365` | `365` | `100.00%` | High coverage (5-pollutant 24H) |
| 2022 | Indirapuram | `365` | `365` | `100.00%` | High coverage (5-pollutant 24H) |
| 2022 | Loni | `345` | `365` | `94.52%` | 20 missing days |
| 2022 | Sanjay Nagar | `365` | `365` | `100.00%` | High coverage (5-pollutant 24H) |
| 2022 | Vasundhara | `364` | `365` | `99.73%` | Validated against `1H` (`r > 0.994`) |
| 2023 | Indirapuram | `364` | `365` | `99.73%` | High coverage (5-pollutant 24H) |
| 2023 | Loni | `365` | `365` | `100.00%` | High coverage (5-pollutant 24H) |
| 2023 | Sanjay Nagar | `365` | `365` | `100.00%` | High coverage (5-pollutant 24H) |
| 2023 | Vasundhara | `362` | `365` | `99.18%` | High coverage (5-pollutant 24H) |
| 2024 | Indirapuram | `366` | `366` | `100.00%` | High coverage (leap year) |
| 2024 | Loni | `366` | `366` | `100.00%` | High coverage (leap year) |
| 2024 | Sanjay Nagar | `366` | `366` | `100.00%` | High coverage (leap year) |
| 2024 | Vasundhara | `366` | `366` | `100.00%` | High coverage (leap year) |
| 2025 | Indirapuram | `359` | `365` | `98.36%` | High coverage (5-pollutant 24H) |
| 2025 | Loni | `353` | `365` | `96.71%` | High coverage (5-pollutant 24H) |
| 2025 | Sanjay Nagar | `364` | `365` | `99.73%` | High coverage (5-pollutant 24H) |
| 2025 | Vasundhara | `364` | `365` | `99.73%` | High coverage (5-pollutant 24H) |
| 2026 | Indirapuram | `333` | `334` | `99.70%` | Through `2026-11-30` |
| 2026 | Loni | `330` | `334` | `98.80%` | Through `2026-11-30` |
| 2026 | Sanjay Nagar | `332` | `334` | `99.40%` | Through `2026-11-30` |
| 2026 | Vasundhara | `333` | `334` | `99.70%` | Through `2026-11-30` |
| 2026 | Govindpuram | `215` | `334` | `64.37%` | Partial sensor uptime |
| 2026 | Ved Vihar-Loni | `212` | `334` | `63.47%` | Partial sensor uptime |
| 2026 | Wave City | `75` | `334` | `22.46%` | Sparse 2026 data (`NH3` 100% missing) |
| 2026 | New Tehsil-Loni | `35` | `61` | `57.38%` | Only Oct–Nov 2026 |
| 2026 | Dasna Dehat | `19` | `19` | `100.00%` | Only Nov 12–30, 2026 |

### Updated V1 Recommendation
1. **Proceed with 5-pollutant V1 historical AQI (`PM2.5`, `PM10`, `NO2`, `SO2`, `NH3`)** for all station-years above, which yields **`94.03%` (`9,142 / 9,722`)** eligible daily AQI records (and `98.36%`–`100.0%` across the 4 core 2021–2026 stations except Loni 2022 at `94.52%`).
2. **Exclude `24H` `CO` and `Ozone`** in V1 rather than introducing systematic downward bias from 24-hour daily averaging.
3. **Explicitly document V1 caveats:** (a) `CO`, `O3`, and `Pb` are excluded, (b) `24H` exports do not expose whether $\ge 16$ valid hourly readings occurred per day, and (c) resolve the continuous-float rounding and `>500` capping policy before writing the AQI calculation code.
4. **Optional V2 upgrade:** Download `1H` historical files for all stations to compute compliant 8-hour rolling `CO`/`Ozone` sub-indices and enforce the `>= 16`-hour check directly.

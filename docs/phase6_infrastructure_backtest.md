# Phase 6 — Task 6.3: Pre-Registered Historical Infrastructure Exposure Backtest

**Status:** Pre-Registered & Executed (`2026-12-10`); Pending Gate 3 Joint Developer Review  
**Track:** Track B — Internal Research Only (`99acres_asking_prices_v1` gated)  
**Independence:** Strictly independent of Phase 5 scoring (`v0.1-frozen`).

---

## 1. Pre-Registered Analysis Plan (Fixed Before Running Backtest)

- **Pre-Registration Date:** `2026-12-10`
- **Primary Hypothesis ($H_1$):** Localities within `<= 2.0 km` straight-line distance of the Namo Bharat RRTS Priority Section (`INFRA-04`, operational `2023-10-20` / `2023-Q4`) experienced different subsequent excess quarterly asking-price appreciation (relative to `NHB RESIDEX Ghaziabad HPI@Assessment`) compared with less-exposed pilot localities (`> 3.0 km`).
- **Secondary Hypotheses ($H_2$):**
  1. *Pre-operational anticipation:* Excess appreciation shifts in `[-2Q, -1Q]` (`2023-Q2`–`2023-Q3`) prior to `2023-Q4` operational commencement. (Note: `INFRA-04` announcement `2019-03-08` and construction start `2019-06-01` precede the `2022-Q1` price series and cannot be tested directly.)
  2. *Full-corridor RRTS (`INFRA-05`, operational `2026-02-22` / `2026-Q1`):* Short-horizon `[+1Q, +2Q]` (`2026-Q2`–`2026-Q3`) raw QoQ check (note: `NHB RESIDEX` ends `2025-Q4`).
  3. *Pratap Vihar exploratory case:* Descriptive, explicitly anecdotal check of Pratap Vihar (`INFRA-07` Delhi-Meerut Expressway `0.399 km`, operational `2021-04-01`).
- **Eligible Projects & Milestones:**
  - Primary test: `INFRA-04` (Operational `2023-10-20` → `2023-Q4`).
  - Secondary short-horizon test: `INFRA-05` (Operational `2026-02-22` → `2026-Q1`).
  - Excluded from event-study (operational before `2022-Q1`): `INFRA-01` (`2011-07-14`), `INFRA-02` (`2019-03-08`), `INFRA-03` (`2019-03-09`), `INFRA-06` (`2018-03-30`), `INFRA-07` (`2021-04-01`).
  - Excluded from event-study (proposed, no milestone dates): `INFRA-08`, `INFRA-09`.
- **Comparison Group Selection Rules (Fixed Before Analysis):**
  - Primary study group = the `5` canonical pilot localities (`validated_localities.json`). No additional localities are added because `99acres` collection is limited to these `5` localities under Track B. Because all `5` localities lie within `0.91`–`3.98 km` of `INFRA-04` and $N=5$ clusters is small, the design is pre-specified as **quasi-experimental / exploratory** rather than causal.
  - **Exposed group (`<= 2.0 km` to `INFRA-04`):** `Vasundhara` (`0.910 km`), `Mohan Nagar` (`1.966 km`, `Flat/Apartment` only).
  - **Less-exposed comparison group (`> 3.0 km` to `INFRA-04`):** `Pratap Vihar` (`3.138 km`, `Flat/Apartment` only), `Indirapuram` (`3.300 km`), `Vaishali` (`3.979 km`).
  - **Balanced complete-case sensitivity pair:** `Vasundhara` (`19/19` obs) vs `Indirapuram` + `Vaishali` (`19/19` obs each), evaluated separately for `Flat/Apartment` and `Builder Floor`.
- **Outcome Definition & Primary Metric:**
  - Primary outcome: **Excess QoQ Appreciation** $\text{ExcessQoQ}_{l,t} = \text{QoQ}_{l,t} - \text{QoQ}^{\text{NHB Assessment}}_t$ (percentage points), using `NHB RESIDEX (HPI@Assessment)` Ghaziabad (`2022-Q1`–`2025-Q4`).
  - Secondary outcome: Raw `QoQ %` (`2022-Q2`–`2026-Q3`).
- **Observation Period & Event Windows (`INFRA-04`, `t = 0` at `2023-Q4`):**
  - Pre-event window: `[-6Q, -1Q]` (`2022-Q2`–`2023-Q3`).
  - Event quarter: `0Q` (`2023-Q4`).
  - Post-event windows: `[+1Q, +4Q]` (`2024-Q1`–`2024-Q4`) and `[+1Q, +8Q]` (`2024-Q1`–`2025-Q4`, end of NHB `HPI@Assessment` series).
- **Mandatory Pre-Trend & Placebo Tests:**
  - *Pre-trend test:* Difference in mean `ExcessQoQ` between Exposed and Comparison groups across `[-6Q, -2Q]` (`2022-Q2`–`2023-Q2`) and linear pre-trend slope check.
  - *Placebo test:* Fake operational milestone at `2022-Q4` (`4` quarters prior to `2023-Q4`), evaluated strictly within the pre-event period (`2022-Q2`–`2023-Q3`).
- **Exclusion & Missing-Data Rules:**
  - Exclude partial `2026-Q4` (`"Till Nov 2026"`).
  - Exclude `Mohan Nagar — Builder Floor` (`2/19` obs).
  - Never interpolate missing `2023-Q4`, `2024-Q1`, `2025-Q4` observations; compute group means over non-missing observations and run balanced complete-case sensitivity (`Vasundhara` vs `Indirapuram` + `Vaishali`).
- **Confounders:** Property supply/new launches, sub-BHK property mix shifts, locality maturity (`Vaishali`/`Indirapuram` vs `Pratap Vihar`), simultaneous corridors (`INFRA-02`/`06`/`07`), RBI interest-rate cycle, and small cluster count ($N=5$).

---

## 2. Historical Infrastructure Inventory (`INFRA-01`–`INFRA-09`)

Full CSV artifact: [task6_3_infra_inventory.csv](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/backend/research/real_estate_prices/data/processed/task6_3_infra_inventory.csv)  
Project-locality exposure artifact (`45` pairs): [task6_3_project_locality_exposure.csv](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/backend/research/real_estate_prices/data/processed/task6_3_project_locality_exposure.csv)

| Project ID | Project Name | Type | Status | Announcement | Construction Start | Operational Date | `2022-Q1`–`2026-Q3` Backtest Role |
|---|---|---|---|---|---|---|---|
| `INFRA-01` | DMRC Blue Line (Vaishali) | Metro | Operational | `2009-01-01` | `2009-06-01` | `2011-07-14` | Excluded (operational pre-2022) |
| `INFRA-02` | DMRC Red Line Ext (Shaheed Sthal) | Metro | Operational | `2014-04-01` | `2014-06-01` | `2019-03-08` | Excluded (operational pre-2022) |
| `INFRA-03` | DMRC Blue Line Ext (Electronic City) | Metro | Operational | `2015-01-01` | `2015-06-01` | `2019-03-09` | Excluded (operational pre-2022) |
| **`INFRA-04`** | **Namo Bharat RRTS Priority (Sahibabad–Duhai)** | RRTS | Operational | `2019-03-08` | `2019-06-01` | **`2023-10-20` (`2023-Q4`)** | **Primary Event-Study / DID** |
| **`INFRA-05`** | **Namo Bharat RRTS Full (82.15 km)** | RRTS | Operational | `2019-03-08` | `2019-06-01` | **`2026-02-22` (`2026-Q1`)** | **Secondary Short-Horizon Check** |
| `INFRA-06` | Hindon Elevated Road | Road | Completed | `2014-11-01` | `2014-11-01` | `2018-03-30` | Excluded (operational pre-2022) |
| `INFRA-07` | Delhi-Meerut Expressway (NH-9/DME) | Expressway | Completed | `2015-12-31` | `2016-01-01` | `2021-04-01` | Excluded (operational pre-2022; Pratap Vihar context) |
| `INFRA-08` | Ghaziabad Metro Ext (Electronic City–Sahibabad) | Metro | Proposed | `2019-01-01` | — | — | Excluded (proposed, no sanction/dates) |
| `INFRA-09` | Ghaziabad Metro Ext (Vaishali–Mohan Nagar) | Metro | Proposed | `2019-01-01` | — | — | Excluded (proposed, no sanction/dates) |

---

## 3. Backtest Results (`INFRA-04` Operational `2023-Q4`)

Reproducible script: [task6_3_infra_backtest.py](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/backend/research/real_estate_prices/scripts/task6_3_infra_backtest.py)  
Backtest dataset: [task6_3_backtest_dataset.csv](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/backend/research/real_estate_prices/data/processed/task6_3_backtest_dataset.csv)  
Event-study chart: [task6_3_rrts_event_study.svg](file:///Users/samitkumar/Desktop/Neighborhood-Quality-Score/backend/research/real_estate_prices/docs/charts/task6_3_rrts_event_study.svg)

### 3.1 Pre-Trend & Placebo Diagnostic Tests (Mandatory)

| Diagnostic Test | Sample | Exposed (`<=2 km`) | Comparison (`>3 km`) | Result & Interpretation |
|---|---|---:|---:|---|
| **Pre-trend (`[-6Q, -2Q]`)** | `Flat/Apartment` (All 5) | Mean `+1.715 pp`, Slope `+0.844/Q` | Mean `+0.113 pp`, Slope `+2.133/Q` | **Non-parallel pre-trends:** Exposed already led in level, while slopes diverged. |
| **Pre-trend (`[-6Q, -2Q]`)** | `Flat/Apartment` (Balanced 3) | Mean `+4.162 pp`, Slope `+0.234/Q` | Mean `+1.444 pp`, Slope `+1.085/Q` | **Non-parallel pre-trends:** Vasundhara outpaced Indirapuram/Vaishali well before `2023-Q4`. |
| **Placebo (`2022-Q4` fake cutoff)** | `Flat/Apartment` (All 5) | Pre `-3.283` → Post `+3.353 pp` | Pre `-5.743` → Post `-0.809 pp` | **Spurious Placebo DID = `+1.702 pp`** (no real event occurred in `2022-Q4`). |
| **Placebo (`2022-Q4` fake cutoff)** | `Flat/Apartment` (Balanced 3) | Pre `-1.964` → Post `+7.003 pp` | Pre `-0.997` → Post `+0.506 pp` | **Failed Placebo Check (DID = `+7.464 pp`)**: Strong pre-event divergence mimics a treatment effect. |

### 3.2 Difference-in-Differences & Anticipation Estimates (`ExcessQoQ` vs `NHB HPI@Assessment`)

| Specification | Exposed Pre (`[-6Q,-1Q]`) | Comp. Pre (`[-6Q,-1Q]`) | Exposed Post | Comp. Post | DID Estimate (`pp/Q`) |
|---|---:|---:|---:|---:|---:|
| **Flat/Apartment — All 5 (`[+1Q, +4Q]`)** | `+2.345` | `-0.533` | `+0.708` | `+1.360` | **`-3.530`** |
| **Flat/Apartment — All 5 (`[+1Q, +8Q]`)** | `+2.345` | `-0.533` | `+2.699` | `+2.359` | **`-2.538`** |
| **Flat/Apartment — Balanced 3 (`[+1Q, +4Q]`)** | `+5.724` | `+0.527` | `-1.542` | `+0.448` | **`-7.187`** |
| **Flat/Apartment — Balanced 3 (`[+1Q, +8Q]`)** | `+5.724` | `+0.527` | `+0.118` | `+0.973` | **`-6.052`** |
| **Builder Floor — Balanced 3 (`[+1Q, +4Q]`)** | `+2.344` | `+0.563` | `-0.401` | `+2.090` | **`-4.272`** |
| **Builder Floor — Balanced 3 (`[+1Q, +8Q]`)** | `+2.344` | `+0.563` | `-0.867` | `-0.084` | **`-2.564`** |
| **Anticipation (`[-6Q,-3Q]` vs `[-2Q,-1Q]`, All 5)** | `+3.003` | `-1.069` | `+1.030` | `+0.539` | **`-3.581`** |
| **Anticipation (`[-6Q,-3Q]` vs `[-2Q,-1Q]`, Balanced 3)** | `+5.864` | `+0.488` | `+5.443` | `+0.605` | **`-0.538`** |

### 3.3 Secondary Checks (`INFRA-05` & Pratap Vihar Exploratory Case)
- **`INFRA-05` (`2026-Q1` Full-Corridor RRTS Operational, raw `QoQ` in `2026-Q2`–`2026-Q3`):** Exposed mean raw `QoQ` was `+9.277%` (`Flat/Apartment`) and `+11.845%` (`Builder Floor`) vs Comparison `+5.078%` and `+5.800%` (`+4.199 pp` / `+6.045 pp`), but with only `2` quarters and no `2026` NHB benchmark overlap, this is purely descriptive and non-causal.
- **Pratap Vihar Exploratory Case (Explicitly Anecdotal):** `Flat/Apartment` (`13` complete QoQ pairs) averaged `+4.537%` QoQ (`+1.641 pp` excess over NHB `HPI@Assessment`), and `Builder Floor` (`7` pairs) averaged `+5.756%` QoQ. Because `INFRA-07` (Delhi-Meerut Expressway, `0.399 km`) became operational in `2021-04-01` *before* our `2022-Q1` price series, and Pratap Vihar has missing quarters (`2023-Q4`, `2024-Q1`, `2025-Q4`) and a lower `2022-Q1` base (`₹4,250/sqft`), its appreciation cannot be attributed causally to infrastructure proximity.

---

## 4. Deviations, Limitations & Honest Conclusion

- **Deviations from Pre-Registered Plan:** None. All hypotheses, groups, exclusions, and diagnostics followed Section 1.
- **Key Limitations:** Small cluster count ($N=5$ localities), straight-line proxy distances rather than station-access travel times, asking prices rather than registered transactions, missingness in `Mohan Nagar` / `Pratap Vihar` around `2023-Q4`–`2024-Q1`, and `INFRA-01..03, 06, 07` predating `2022-Q1`.
- **Conclusion:** **Negative / Inconclusive.** Failed pre-trend equivalence and a `+7.464 pp` spurious placebo DID in `2022-Q4` rule out any causal claim that `INFRA-04` operation drove higher excess asking-price appreciation. Post-operational DID estimates are consistently negative (`-2.54 pp` to `-7.19 pp`), reflecting mean reversion after strong pre-2023-Q4 growth in Vasundhara rather than a positive operational jump.

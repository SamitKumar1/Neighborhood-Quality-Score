# Phase 5 Task 5.3 — Golden-Value Independent Recomputation Report (`Vasundhara`)

**Locality:** `Vasundhara` (`vasundhara`, `High` coordinate confidence, `way:513482517`)  
**Methodology Version:** `v0.1-frozen` (`config/scoring_spec_v0_1.json`)  
**`score_as_of_date`:** `2026-12-01`  
**Input Snapshot:** [vasundhara_input_snapshot.json](../backend/research/phase5_golden/vasundhara_input_snapshot.json)  
**Golden-Value Spreadsheet:** [phase5_golden_value_vasundhara.xlsx](phase5_golden_value_vasundhara.xlsx) (`5` sheets with live OpenXML Excel formulas: `Summary_Comparison`, `AQI_Seasonal_Summary`, `NDVI_Green_Cover`, `Accessibility_Decay`, `AQI_SubIndex_Daily`)  
**Documented Numerical Tolerance:** `<= 1e-4` on 4-decimal domain/indicator scores (`0` difference on rounded integer overall score).

---

## 1. Raw Input Snapshot Summary
- **AQI (`IND-AQI-01`):** `Vasundhara` CPCB station (`1.8273 km`), `365` days in `2025-12-01`–`2026-11-30` (`363` eligible days meeting `>= 3` pollutants + PM).
- **Green Environment (`IND-GRN-01`):** Sentinel-2 L2A `2026-11-29` (`latest_post_monsoon`, `PB 5.13`, `0.0%` cloud), `veg_pct_gt_0_20 = 49.02%`.
- **Education (`IND-EDU-01`):** `39` OSM `school` records within `<= 5.0 km`.
- **Healthcare (`IND-HC-01`, `IND-HC-02`):** `55` OSM `hospital` records and `23` OSM `clinic` records within `<= 5.0 km`.
- **Operational Transit (`IND-TRN-01`, `IND-TRN-02`):** `30` operational `metro_station` records and `4` operational `rrts_station` records within `<= 10.0 km`.

---

## 2. Independent Arithmetic vs. Scoring Engine Comparison

| Component / Metric | Independent Spreadsheet (`xlsx`) | Scoring Engine (`CurrentQualityScoringEngine`) | Abs. Diff | Tolerance (`1e-4`) |
|---|---:|---:|---:|---|
| **Equal-Season Annual AQI** (`DJF`, `MAM`, `JJAS`, `ON`) | `226.3947` | `226.3947` | `0.0000` | **PASS** |
| **`IND-AQI-01` Normalized Score** | `38.401326` | `38.401326` | `0.000000` | **PASS** |
| **`IND-GRN-01` Normalized Score** | `81.700000` | `81.700000` | `0.000000` | **PASS** |
| **`IND-EDU-01` Raw Decay $A(x)$ / Score** | `7.909239` / `61.268051` | `7.909239` / `61.268051` | `0.000000` | **PASS** |
| **`IND-HC-01` Hospital Decay $A(x)$ / Score** | `15.147658` / `60.234865` | `15.147658` / `60.234865` | `0.000000` | **PASS** |
| **`IND-HC-02` Clinic Decay $A(x)$ / Score** | `3.419023` / `53.263913` | `3.419023` / `53.263913` | `0.000000` | **PASS** |
| **`IND-TRN-01` Metro Decay $A(x)$ / Score** | `1.759201` / `53.976453` | `1.759201` / `53.976453` | `0.000000` | **PASS** |
| **`IND-TRN-02` RRTS Decay $A(x)$ / Score** | `1.039573` / `67.523472` | `1.039573` / `67.523472` | `0.000000` | **PASS** |
| **Domain: Air Quality (`w=0.25`)** | `38.4013` | `38.4013` | `0.0000` | **PASS** |
| **Domain: Operational Transit (`w=0.25`)** | `58.7179` | `58.7179` | `0.0000` | **PASS** |
| **Domain: Healthcare (`w=0.20`)** | `57.7950` | `57.7950` | `0.0000` | **PASS** |
| **Domain: Education (`w=0.15`)** | `61.2681` | `61.2681` | `0.0000` | **PASS** |
| **Domain: Green Environment (`w=0.15`)** | `81.7000` | `81.7000` | `0.0000` | **PASS** |
| **Overall Exact Score (`S0`)** | `57.2840` | `57.2840` | `0.0000` | **PASS** |
| **Overall Rounded Central Score** | `57` | `57` | `0` | **PASS** |

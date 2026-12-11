# Phase 9 — Task 9.1: Final Frozen Release Scope

**Document ID:** `docs/phase9_release_scope.md`  
**Date:** `2026-12-11`  
**Baseline:** Phase 8 Approved Code, Data & Methodology (`v0.1-frozen`)  
**Release Classification:** **`Internal Demonstration`** (Target **`Limited Controlled Pilot`** upon human usability sessions; **Public Beta** held)

---

## 1. Approved Scope (Frozen)

| Dimension | Frozen Baseline |
|---|---|
| **Approved Localities (`5`)** | `Vasundhara`, `Vaishali`, `Indirapuram`, `Pratap Vihar`, `Mohan Nagar` (`0` added in Phase 8) |
| **Current Quality Score Methodology** | `v0.1-frozen` (`score_as_of_date = 2026-12-01`), `5` domains (`AQI 0.25`, `Transit 0.25`, `Healthcare 0.20`, `Education 0.15`, `Green Environment 0.15`) |
| **Future Infrastructure Assessment** | Separate categorical evidence summary (`CATEGORICAL_EVIDENCE_SUMMARY_ONLY`, numerical score **suppressed**; `INFRA-08`/`09` lack DPR geometry) |
| **Supported Comparisons** | Common-indicator default across 2–5 localities with per-locality coverage (`availCount/11`) and `coordinate_confidence`; **no automatic winner or composite ranking** |
| **Publicly Eligible Datasets (`16`)** | Auto-inventoried in `docs/generated/phase9_evidence_inventory.json` (`publication_eligibility = public_with_attribution`) |
| **Public Real-Estate Context (Track A)** | City-level `NHB RESIDEX` (Ghaziabad) and `RBI HPI` (Delhi) + dated official infrastructure milestones (`INFRA-01..09`) |

---

## 2. Unavailable, Contextual, Suppressed & Excluded Items

- **Unavailable (`SOURCE_UNAVAILABLE`, never zero-imputed):** `Water Availability` (`IND-WAT-01`), `Power Reliability` (`IND-PWR-01`).
- **Contextual Only (Never in Score):** `Crime` (`crime_ghaziabad_historical_v1`, district/metro-city resolution), `NHB RESIDEX` / `RBI HPI`.
- **Known Limitations Preserved:** `Mohan Nagar` `low`-confidence metro proxy (`[48.04–55.50]`), `Pratap Vihar` `5.055 km` AQI station (`SCORE_AVAILABLE_WITH_LIMITATIONS`), missing municipal ward polygons, and unverified OSM healthcare/school completeness.
- **Internal-Only / Restricted (Track B — Never Published):**
  - `99acres_asking_prices_v1` (`167` rows, `gated_pending_licensing`) & derived CAGRs
  - `up_circle_rates_ghaziabad_v1` (`internal_only`)
  - Phase 6 `INFRA-04` backtest & deferred ML (`Gate 4: DEFERRED_FAILED_THRESHOLDS`, Ridge deferred, XGBoost not attempted)
- **Explicitly Excluded Features:** Property valuations, investment recommendations, user accounts/trackers, NCR-wide expansion.

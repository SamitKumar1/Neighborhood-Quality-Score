# Phase 9 — Task 9.4: Final Release Decision

**Document ID:** `docs/phase9_release_decision.md`  
**Date:** `2026-12-11`  
**Final Release Version:** `v1.0.0-rc1` (Pending Git Tag on Final Closure Commit)  
**Verified Base Commit:** `00990cf`  
**Methodology Version:** `v0.1-frozen` (`score_as_of_date = 2026-12-01`)  
**Snapshot Date:** `2026-12-11`

---

## 1. Gates 1–3 Review

| Gate | Technical / Automated Status | Remaining Human / External Conditions |
|---|---|---|
| **Gate 1 (Scope, Evidence & Repo Integrity)** | **Technical PASS** (`phase9_evidence_inventory.json` `0` warnings, `0` secrets, `public_property_price_observations = 0`, `22/22` tests) | Exclude Track B `99acres_*.csv` files from any public repo export; joint developer sign-off in `decisions.md`. |
| **Gate 2 (RC Validation, Security & Reproducibility)** | **Technical PASS** (`22/22` RC tests, `vite build` `825ms`, `eslint` `0` errors, `static_fallback/` verified, `2.9M` backup/restore verified) | Independent cold-start reproduction (`PENDING_INDEPENDENT_TESTER`), external methodology review (`PENDING_EXTERNAL_REVIEWER`), live VPS/tag creation. |
| **Gate 3 (Portfolio & Claims Integrity)** | **Documentation PASS** (`README.md`, `architecture.md`, `final_project_report.md`, `portfolio_case_study.md`, `known_limitations.md`, `phase9_claims_evidence_register.md`) | Desktop screenshots, `4–6 min` walkthrough recording, joint contribution sign-off. |

---

## 2. Final Release Classification: **`1. Internal Demonstration`**

- **Decision:** Retain **`Internal Demonstration`** (no automatic promotion).
- **Approved Localities (`5`):** `Vasundhara`, `Vaishali`, `Indirapuram`, `Pratap Vihar`, `Mohan Nagar`.
- **Publication Eligibility:** `16` `public_with_attribution` datasets exposed; `99acres_asking_prices_v1` (`gated_pending_licensing`) and `up_circle_rates_ghaziabad_v1` (`internal_only`) blocked at SQL/API boundaries.
- **Known Limitations:** Governed by `docs/known_limitations.md`.
- **Conditions to Promote to `2. Limited Controlled Pilot`:** Complete external `8–12` participant usability pilot (`>= 80%` per question), independent cold-start reproduction (`<= 60 min`), outside methodology review, and live browser Lighthouse/axe check.

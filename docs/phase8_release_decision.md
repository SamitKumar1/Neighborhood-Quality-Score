# Phase 8 — Task 8.6: Public Beta Governance & Final Release Decision

**Document ID:** `docs/phase8_release_decision.md`  
**Date:** `2026-12-11`  

---

## 1. Public Beta Governance Checklist (Part I)

| Governance Requirement | Assessment | Status |
|---|---|---|
| **1. Terms & Disclaimer Review** | `TermsAndPrivacyPage.tsx` includes all 7 required disclaimers and explicitly discloses that it has **not undergone formal external legal review**. | **Hold for Public Beta** |
| **2. Contact & Correction Route** | `/report-issue` (`POST /api/v1/issues`) handles data corrections, locality associations, licensing/attribution, takedowns, and publication issues with a public **5-working-day acknowledgement target**. | **Pass** |
| **3. Tested Suppression Procedure** | DB-backed `publication_overrides` + `ops_cli.py` + `ScoringService.clear_caches()` verified for locality scores, indicators, and datasets without redeployment (`test_phase7_ops_and_kill_switch.py`). | **Pass** |
| **4. Safety, Crime & AQI Wording** | Verified across UI & API: AQI is station-level, crime is district/macro-level (`NON-COMPARABLE` at locality level), proximity ≠ road travel time, score ≠ individual property/building quality. | **Pass** |
| **5. Post-Release Ownership** | Shared two-developer ownership documented in `docs/phase7_runbook.md`: both developers check `/api/v1/issues` & `health_monitor.py`, both can invoke `ops_cli.py suppress`, verify corrections, and update `/changelog`. No 24/7 support implied. | **Pass** |

---

## 2. Formal Release Classification Decision (Part J)

- **Selected Current Classification:** **`1. Internal Demonstration`**
- **Target Next Classification (Upon Pilot Execution):** **`2. Limited Controlled Pilot`**
- **Public Beta (`3`) / Wider Release (`4`):** **NOT APPROVED**
  - **Reasons:** (1) External `8–12` participant usability pilot sessions have not yet been executed (`Gate 6` open), (2) `Terms & Disclaimer` has not yet undergone qualified external legal review, and (3) live browser Lighthouse/axe & mobile 4G verification remains pending.
  - **Scope Reminder:** The `5`-locality Ghaziabad cohort (`Vasundhara`, `Vaishali`, `Indirapuram`, `Pratap Vihar`, `Mohan Nagar`) is a data-availability demonstration scope, **not** representative of Delhi NCR.

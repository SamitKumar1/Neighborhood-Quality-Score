# Phase 8 — Task 8.1: Phase 7 Outcome Audit & Breadth-versus-Depth Decision

**Document ID:** `docs/phase8_pilot_outcome_review.md`  
**Date:** `2026-12-11`  
**Reference Cohort:** `Vasundhara`, `Vaishali`, `Indirapuram`, `Pratap Vihar`, `Mohan Nagar`

---

## 1. Review of Actual Phase 7 Outcomes (Part A)

| Artifact / Check | Observed Phase 7 Outcome |
|---|---|
| **Release Classification (`docs/phase7_completion_report.md`)** | **`Internal Demonstration`** — technical engineering, security, publication-boundary, and local backup/restore safeguards passed; external pilot sessions & live cloud deployment remain open. |
| **Publication Boundary & Security (`docs/phase7_security_and_publication_hardening.md`)** | **Gate 2 PASS** — `20/20` Phase 6 & 7 tests passing; `99acres_asking_prices_v1` (`gated_pending_licensing`) and `up_circle_rates_ghaziabad_v1` (`internal_only`) strictly blocked at SQL/repository/API boundaries. |
| **QA & Latency (`docs/phase7_test_report.md`)** | **Gate 4 CONDITIONAL PASS** — warm `p95` latencies: Overview `52.5 ms`, Score `4.2 ms`, Compare `163.2 ms` (`< 750 ms` criterion). Live browser Lighthouse Accessibility (`>= 90`) and mobile 4G load (`< 4 s`) remain unmeasured (`lighthouse` CLI absent). |
| **Hosting & Operations (`docs/phase7_hosting_decision.md`, `phase7_runbook.md`)** | Dockerized stack (`docker-compose.prod.yml`), runtime kill switch (`publication_overrides`), `2.9M` backup/restore verified (`7/7` tables matched). Live external VPS provisioning awaits operator credentials. |
| **Data Inventory & DB Ops State (`docs/phase7_data_as_of_inventory.md`)** | `18` datasets inventoried (`16` `public_with_attribution`, `2` restricted); PostgreSQL currently holds `1` changelog entry (`v0.1-frozen`), `0` public issue reports, `0` active suppressions. |

---

## 2. Review of Pilot Comprehension Results (Part B)

**Observed Pilot Status (`docs/phase7_pilot_evaluation.md`):**
- **Participants Recruited / Tested:** **`0` external human sessions conducted in Phase 7** (`0/0` per question for `Q1–Q10`).
- **Per-Question Comprehension Table:**

| Q# | Topic | Correct / Total | Misunderstanding / Cause / Required Correction | Retest |
|---|---|---|---|---|
| Q1–Q10 | Missingness, AQI station resolution, Crime resolution, Current Score vs Growth, Future Infra, Asking vs Transaction, City HPI, Valuation/Advice, 5-Locality Scope | `0/0` (Pending) | No human session data collected yet. Cannot assume comprehension passes `>= 80%` until `8–12` external NCR homebuyers complete the pre-registered script. | Pending |

---

## 3. Consolidated Improvement Backlog (Part C)

Prioritized strictly in Phase 8 order:
1. **Publication & Data-Integrity Issues:** None currently open (`20/20` boundary suite passing). Maintain continuous CI enforcement.
2. **Critical Comprehension & QA Gates (Major — Carried from Phase 7):**
   - **P8-MAJ-01:** Execute the pre-registered `8–12` external NCR homebuyer usability pilot (`docs/phase7_pilot_evaluation.md`) and live browser Lighthouse/axe + mobile 4G verification (`docs/phase7_test_report.md`).
3. **Weak or Misleading Locality Evidence (Major):**
   - **P8-MAJ-02:** `Pratap Vihar` relies on a `5.055 km` AQI monitoring station (`> 5.0 km` full-confidence threshold, triggering `SCORE_AVAILABLE_WITH_LIMITATIONS`). Reassess station proximity/exposure and clarity of station-level disclosures.
   - **P8-MAJ-03:** OSM education (`osm_education_v1`) and healthcare (`osm_healthcare_v1`) records lack ground-truth verification against official/local directories (e.g., UDISE+ / clinical registries or field spot-checks).
4. **Geographic Reference & Coverage Problems (Major):**
   - **P8-MAJ-04:** `Mohan Nagar` uses a `low`-confidence metro proxy (`node:6397652318`, `N=500` Monte Carlo spread `[48.04–55.50]`). Investigate whether a higher-confidence residential centroid or verified boundary polygon can be established without altering methodology weights.
   - **P8-MAJ-05:** All 5 localities lack official municipal ward polygons (`boundary_availability_status = 'unavailable'`).
5. **Product Usability (Minor):**
   - **P8-MIN-01:** Large `vendor-plotly` bundle (`4.64 MB` / `1.43 MB` gzip) — monitor mobile 4G impact during live browser QA.
6. **Optional Enhancements (Enhancement):**
   - **P8-ENH-01:** Evaluate whether any validated locality-level source exists for `Water Availability` and `Power Reliability` (or whether a strictly separated, labelled self-reported evidence channel is warranted).
   - **P8-ENH-02:** Define a frozen, consistent **Locality Eligibility Policy** before considering any future locality expansion.

---

## 4. Breadth-versus-Depth Decision Analysis (Part D)

| Criterion | Option A: Geographic Breadth (Add Localities) | Option B: Existing-Locality Depth (**Selected Base**) | Option C: Revisit Water & Power | Option D: Mixed (Depth + Bounded Water/Power Audit; Expansion Deferred) (**Selected**) |
|---|---|---|---|---|
| **Expected homebuyer value** | High only if data is solid; otherwise spreads thin evidence | **Highest** — directly fixes `Mohan Nagar` proxy, `Pratap Vihar` AQI, & OSM ground-truthing | High *if* official utility data exists; risky if anecdotal | **Highest** — strengthens the 5 baseline localities and settles water/power feasibility honestly |
| **Evidence reliability** | Low/medium risk of uneven coverage | **High** — improves ground-truth accuracy of existing scores | Unknown until official/utility sources are audited | **High** — no unvalidated numerical indicators introduced |
| **Implementation effort** | High (geocoding, ETL, spatial joins, QA per locality) | **Moderate** — focused on 5 existing localities | Low–Moderate (research & optional non-scoring log) | **Moderate** — fits cleanly within two-developer capacity |
| **Ongoing maintenance** | High — multiplies refresh & QA burden | **Low** — preserves manageable 5-locality scope | Low if non-scoring / research-only | **Low** — keeps maintenance footprint bounded |
| **Geographic coverage** | Expands beyond 5 localities (still not NCR-representative) | Remains 5 Ghaziabad localities (honestly scoped) | Remains 5 Ghaziabad localities | Remains 5 Ghaziabad localities (**0 new localities added unless depth & pilot gates clear first**) |
| **Risk to existing score integrity** | Medium–High if eligibility is stretched | **Low** — baseline preserved, versioned if refined | **Zero** if kept strictly separate from V1 score | **Low** — preserves `v0.1-frozen` baseline and separation rules |
| **2-Developer Capacity Fit** | Poor (while Phase 7 pilot & depth items are open) | **Strong** | **Strong** | **Strong** |

### Selected Strategy: **Option D (Depth-First: Existing-Locality Depth + Bounded Water/Power Feasibility Audit; Geographic Expansion Deferred)**
1. **Primary Focus (Depth):** Close the open Phase 7 usability pilot (`8–12` participants) and live browser accessibility/mobile checks, then prioritize **existing-locality evidence quality** (`Mohan Nagar` reference point, `Pratap Vihar` AQI coverage, OSM education/healthcare/transit/green-space ground-truthing, and infrastructure register refresh).
2. **Bounded Water & Power Research (Non-Scoring):** Audit whether any official/utility locality-level dataset exists for Ghaziabad water supply and power reliability. If none exists, **do not invent a numerical indicator**; any user-reported channel (if pursued) must remain strictly separate from the numerical Current Quality Score.
3. **Expansion Deferred:** Establish a frozen, consistent **Locality Eligibility Policy** in Phase 8, but **defer adding new localities** (`0` expansion cohort) until the baseline 5 localities pass depth audits and the usability pilot. *(Per Phase 8 Principle 14: "No expansion is a valid outcome of this phase.")*

---

## 5. Gate 1 — Evidence-Based Direction Status
- **Technical Audit & Options Comparison:** Complete (`docs/phase8_pilot_outcome_review.md` + `docs/decisions.md`).
- **Approval:** **Pending Developer 1 & Developer 2 Joint Sign-Off** in `docs/decisions.md`.

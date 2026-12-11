# Phase 7 — Task 7.6: Controlled Homebuyer Usability Pilot Evaluation

**Document ID:** `docs/phase7_pilot_evaluation.md`  
**Protocol Frozen In:** `docs/decisions.md` (`2026-12-11`)  
**Status:** **Protocol Pre-Registered & Ready; External Participant Sessions Pending**

> **Methodological Disclosure:** A usability pilot of `8–12` participants is a qualitative comprehension and usability study, **not** statistical proof that the platform is suitable for all NCR homebuyers.

---

## 1. Recruitment & Consent Protocol (Parts A & E)

- **Target Sample:** `8–12` participants, including real or prospective NCR homebuyers not affiliated with the developers (avoiding exclusive reliance on friends/classmates).
- **Consent & Privacy Script (Read Before Each Session):**
  - Explain that the session evaluates whether the platform's data, limitations, and scores are understandable.
  - Obtain verbal/written consent to take **anonymous notes** under participant IDs (`P-01` through `P-12`).
  - Any screen/audio recording is **strictly optional**; if declined, only anonymous written notes are recorded.
  - No names, phone numbers, or emails are published.

---

## 2. Pre-Registered 10-Task Script & Comprehension Questions (Parts B, C, D)

### Fixed Task Script
1. Find `Vasundhara` or another assigned pilot locality.
2. Open its locality profile and identify what the Current Quality Score includes.
3. Find an unavailable indicator (`Water` or `Power`) and explain what it means.
4. Locate the AQI evidence and identify its geographic resolution (monitoring station).
5. Compare two localities side-by-side.
6. Find school and healthcare accessibility information.
7. Inspect a future infrastructure item and identify its status/evidence (`Proposed`, numeric score suppressed).
8. Find historical real-estate context (`/real-estate`) and distinguish it from a price prediction.
9. Open the methodology and sources/licences/disclaimer pages.
10. Find the `Report a Data Issue` workflow.

### Pre-Registered Comprehension Questions (`>= 80%` Per-Question Pass Bar)

| # | Question | Accepted Correct Understanding | Round 1 Score (`n/N`) | Status |
|---|---|---|---|---|
| Q1 | Does a missing indicator mean it scored zero? | No — missing means required data is unavailable or ineligible. | *Pending sessions* | Pending |
| Q2 | Is the displayed AQI measured at this exact property? | No — it comes from an identified monitoring station (contextual evidence). | *Pending sessions* | Pending |
| Q3 | Does the Current Quality Score predict property price growth? | No — it is a separate assessment of selected quality indicators. | *Pending sessions* | Pending |
| Q4 | Does a nearby infrastructure project guarantee direct connectivity? | No — proximity does not establish access, completion, or benefit. | *Pending sessions* | Pending |
| Q5 | Is the crime figure necessarily specific to this locality? | No — crime data is district/metropolitan-level context. | *Pending sessions* | Pending |
| Q6 | Does the Future Infrastructure Assessment guarantee completion? | No — status and supporting evidence must be checked. | *Pending sessions* | Pending |
| Q7 | Does an asking price represent a completed property transaction? | No — asking prices and transaction prices are different. | *Pending sessions* | Pending |
| Q8 | Is a city-level housing index the price of this locality? | No — it is a broader city/regional benchmark, not a locality price. | *Pending sessions* | Pending |
| Q9 | Does the platform provide a valuation or investment recommendation? | No — it is an informational research tool. | *Pending sessions* | Pending |
| Q10 | Does the five-locality pilot represent all of NCR? | No — it is a limited demonstration scope. | *Pending sessions* | Pending |

---

## 3. Anonymous Participant & Fix-and-Retest Log (Parts F & G)

- **Feedback Severity Taxonomy:** `Critical misunderstanding` | `Major usability issue` | `Minor usability issue` | `Suggestion`.
- **Participant Records (`P-01`..`P-12`):** *To be populated during moderated usability sessions.*
- **Fix-and-Retest Log:** *If any question scores `< 80%` or a Critical misunderstanding occurs in Round 1, one focused UI/copy fix and retest round will be recorded here with original and retest `n/N` results reported separately.*

---

## 4. Current Release Classification & Gate 6 Status (Part I)

- **Current Classification:** **`1. Internal Demonstration`** (all automated engineering, security, publication-boundary, backup/restore, and latency checks pass; external human usability sessions and live browser Lighthouse/axe checks remain open).
- **Target Pilot Classification (Upon Gate 6 Closure):** **`2. Limited Controlled Pilot`** (for a restricted group of NCR homebuyer participants, never Public Beta or Wider Release).
- **Gate 6 Status:** **OPEN (Pending Human Field Sessions & Screen-Recorded Walkthrough).**

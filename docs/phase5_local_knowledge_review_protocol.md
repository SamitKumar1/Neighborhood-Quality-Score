# Phase 5 Task 5.5 — Local-Knowledge Validation Review Protocol (5–10 Reviewers)

**Status:** **Protocol Ready — Field Collection Pending External Resident Reviewers** *(No fabricated reviewer quotes or scores are recorded.)*  
**Linked Methodology:** [docs/phase5_methodology.md](phase5_methodology.md) (Section 21)

---

## 1. Reviewer Recruitment & Privacy Rules
- **Target Sample:** `5–10` adults who currently live in, commute through, or have active homebuying familiarity with one or more of the five Ghaziabad pilot localities (`Vasundhara`, `Vaishali`, `Indirapuram`, `Pratap Vihar`, `Mohan Nagar`).
- **Privacy:** Collect **zero** personally identifying information (no names, phone numbers, addresses, or emails). Record only locality familiarity (`locality_code`), role (`resident` / `commuter` / `prospective_buyer`), and years of familiarity (`<2`, `2–5`, `>5`).
- **Epistemic Boundary:** A `5–10` person qualitative review is a **sanity check against lived experience**, not a statistically representative survey, and must never trigger arbitrary weight overrides to match individual preferences.

---

## 2. Evidence Packet Presented to Each Reviewer

| Locality | V1 Score | Sensitivity Range (`S0–S4`) | Tier | Strongest / Weakest Domains | Mandatory Limitations & Disclosures |
|---|---:|---|---|---|---|
| **Vaishali** | `64` | `[60–71]` | `Moderate` | Strongest: Green (`79.6`), Edu (`73.8`) / Weakest: AQI (`42.6`) | Shares `Indirapuram` CPCB station (`2.288 km`); Water & Power excluded (`Unavailable`) |
| **Vasundhara** | `57` | `[55–63]` | `Moderate` | Strongest: Green (`81.7`) / Weakest: AQI (`38.4`) | `Vasundhara` CPCB station (`1.827 km`, Winter AQI `348.25`); Water & Power excluded |
| **Indirapuram** | `56` | `[52–63]` | `Moderate` | Strongest: Green (`67.8`), HC (`67.7`) / Weakest: AQI (`42.6`) | Overlaps `[52–63]` with Vasundhara; `Indirapuram` CPCB (`1.099 km`); Water & Power excluded |
| **Mohan Nagar** | `53` | `[46–58]` | `Moderate` | Strongest: Green (`71.3`), Transit (`64.7`) / Weakest: AQI (`38.4`) | **`Low` coord confidence** (`node:6397652318` Metro proxy, `0.000 km` artifact; `1 km` jitter `[48.04–55.50]`) |
| **Pratap Vihar** | `44` | `[39–50]` | `Developing` | Strongest: HC (`57.0`), Green (`51.5`) / Weakest: Edu (`35.4`) | **Weak AQI proximity** (`5.055 km` to Indirapuram); NDVI includes `21.84%` grass/crop; Water & Power excluded |

---

## 3. Structured Review Questions & Response Log Template

Ask each reviewer:
1. **Alignment:** Where do the domain breakdowns and relative ranges (`Vaishali` > `Vasundhara` / `Indirapuram` > `Mohan Nagar` > `Pratap Vihar`) match your lived experience?
2. **Contradictions:** Where does the assessment contradict your experience on the ground?
3. **Misleading Indicators:** Which specific indicator (`AQI`, `Schools`, `Hospitals/Clinics`, `Green Cover`, `Metro/RRTS`) feels misleading (e.g., OSM missing local schools/clinics, straight-line distance crossing NH-9/Hindon barriers, or NDVI capturing unmaintained grass)?
4. **Missing Conditions:** Which omitted factors matter most locally (e.g., Water supply hours, PVVNL power cuts, traffic bottlenecks, waterlogging, street lighting/safety)?
5. **Geographic Proxy Effects:** Does the Mohan Nagar Metro-node proxy (`Low` confidence) or Pratap Vihar `5.055 km` AQI station explain any disagreement?

| Reviewer ID | Familiarity Locality & Role | Years | Alignment Notes | Concrete Contradictions | Misleading Indicators | Missing Factors | Follow-Up Data Audit Needed? |
|---|---|---|---|---|---|---|---|
| `REV-01` | *Pending external session* | — | — | — | — | — | — |

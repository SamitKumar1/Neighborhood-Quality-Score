# Water and Power Data Source Research

**Status:** Joint review completed — **both Water Availability and Power Reliability are `Deferred due to insufficient evidence` for V1**.  
**Detailed evidence:** `backend/research/water_power/docs/water_feasibility_report.md`, `backend/research/water_power/docs/power_feasibility_report.md`, and `backend/research/water_power/data/processed/source_technical_audit.csv`

## Research questions

- **Which utility, regulator, government, or survey sources measure household water service and electricity reliability?**
  Water: Ghaziabad Nagar Nigam / Jal Kal (`onlinegnn.com`, `jalkal.onlinegnn.com`), MoHUA/AMRUT SLBs, and CGWB/India-WRIS. Power: PVVNL (`www.pvvnl.org`), UPERC (`www.uperc.org`), Vidyut Pravah (`vidyutpravah.in`), and National Power Portal (`npp.gov.in`).
- **What service standard is measured (hours, continuity, outages, pressure, quality), and over what period?**
  `jalkal.onlinegnn.com` only exposes consumer billing/receipts (`OnlinePayment.aspx`, `Ledger.aspx`), not service continuity. `pvvnl_sample_1.pdf` (`05-12-2026`) only lists *planned* maintenance shutdown hours, omitting unplanned tripping and historical continuity.
- **Does source geography align with localities or only utility zones/feeders/districts?**
  None align cleanly with our 5 pilot localities: MoHUA SLBs are Ghaziabad city-wide, UPERC/Vidyut Pravah are DISCOM/state-wide, and PVVNL notices list free-text feeder/substation names across `GHAZIABAD-1/2/3`.
- **Are historical observations, definitions, and publication schedules stable and accessible?**
  No. `0` CSV/XLSX/JSON feeds were found across all 7 tested portals; `uperc.org` sits behind a Cloudflare JS challenge, and PVVNL news PDFs have no structured historical API.

## Candidate source records

| Utility / dataset | Service measure | URL | Geography | Verified history / cadence | Licence / limitations | Finding |
|---|---|---|---|---|---|---|
| Water — GNN Jal Kal (`jalkal.onlinegnn.com`) & `onlinegnn.com` | Consumer billing portal only (no supply-hour dataset) | https://jalkal.onlinegnn.com | Ghaziabad (billing) | No public supply dataset (`0` CSV/JSON/API) | Only policy PDFs & `.aspx` payment/ledger forms | **Deferred due to insufficient evidence** |
| Water — MoHUA SLB / CGWB (`indiawris.gov.in`) | City SLB targets / aquifer depth | https://indiawris.gov.in/wris/ | City-wide / monitoring wells | Portal SPA (`0` direct files) | City-wide aggregate or groundwater level ≠ tap reliability | **Deferred due to insufficient evidence** |
| Power — PVVNL Shutdown Notices (`pvvnl_sample_1.pdf`) | Planned maintenance shutdown hours | https://www.pvvnl.org | `GHAZIABAD-1/2/3` free-text areas | Daily rolling PDFs (`05-12-2026` inspected) | Excludes unplanned outages; no historical API or locality IDs | **Deferred due to insufficient evidence** |
| Power — UPERC / Vidyut Pravah / NPP | DISCOM/state SAIDI/SAIFI & demand | https://www.uperc.org | Western UP (PVVNL) / State | Cloudflare-gated / annual PDFs | Broad DISCOM/state resolution; not locality-specific | **Deferred due to insufficient evidence** |

Keep unavailable service data missing; do not infer zero or assume uniform service. Both indicators remain excluded from V1 scoring and ML training until verified locality-level utility feeds become available.
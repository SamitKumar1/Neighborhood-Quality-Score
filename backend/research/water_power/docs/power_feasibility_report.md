# Power Reliability Feasibility Report (Task 2.6)

**Joint Classification:** `Deferred due to insufficient evidence`  
**Pilot Localities Checked:** Vasundhara, Vaishali, Indirapuram, Pratap Vihar, Mohan Nagar  
**Evidence Inspected:** `data/raw/power/pvvnl_home.html`, `pvvnl_sample_1.pdf`, `pvvnl_sample_2.pdf`, `uperc_home.html`, `vidyut_pravah.html`, `npp_home.html`

## 1. Source Evaluation

| Source | URL | Format Observed | Technical Checks (Digital / Historical / Locality-Specific / API / Consistent) | Limitations | Decision |
|---|---|---|---|---|---|
| PVVNL Daily News / Shutdown Notices | `https://www.pvvnl.org` (`1796496577.pdf` inspected) | Daily PDF (`DETAIL OF PLANNED SHUTDOWN PVVNL`, `05-12-2026`) | Digital PDF only; **No** API; **No** historical archive; **No** unplanned outages; free-text `CONSUMER AFFECTED AREA` | Planned maintenance only (misses faults/load-shedding); `GHAZIABAD-2/3` often `NIL`; cannot map reliably to 5 localities | **Rejected for V1 scoring** |
| UPERC (Standards of Performance / Tariff Orders) | `https://www.uperc.org` | HTML redirect + Cloudflare JS challenge (`2,002` bytes) | Not programmatically reproducible; regulatory SAIDI/SAIFI reported at **DISCOM-wide (PVVNL)** level | Too broad geographically (Western UP DISCOM aggregate) | **Deferred** |
| Vidyut Pravah & National Power Portal (NPP) | `https://vidyutpravah.in`, `https://npp.gov.in` | HTML dashboards (`0` locality datasets) | State/DISCOM/station level only | No urban locality or feeder-to-neighbourhood resolution | **Rejected** |

## 2. V1 Recommendation
- **Exclude Power Reliability from V1 locality scoring.** Do not treat planned-shutdown PDFs as overall outage reliability, and do not fabricate scores.
- **Unlock path for V2:** Official PVVNL feeder-to-locality mapping plus monthly MDAS `Report 101` (SAIDI/SAIFI) exports at Ghaziabad division/substation level.
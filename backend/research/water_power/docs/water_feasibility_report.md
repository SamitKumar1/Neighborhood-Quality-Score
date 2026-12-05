# Water Availability Feasibility Report (Task 2.6)

**Joint Classification:** `Deferred due to insufficient evidence`  
**Pilot Localities Checked:** Vasundhara, Vaishali, Indirapuram, Pratap Vihar, Mohan Nagar  
**Evidence Inspected:** `data/raw/water/gnn_main.html`, `gnn_jalkal.html`, `india_wris.html`, `data/processed/source_technical_audit.csv`, `discovered_links.json`

## 1. Source Evaluation

| Source | URL | Format Observed | Technical Checks (Digital / Historical / Locality-Specific / API / Consistent) | Limitations | Decision |
|---|---|---|---|---|---|
| Ghaziabad Nagar Nigam & Jal Kal Portal | `https://onlinegnn.com`, `https://jalkal.onlinegnn.com` | HTML (`.aspx`), `3` policy PDFs (`0` CSV/JSON/API) | Digital consumer billing only (`OnlinePayment.aspx`, `Ledger.aspx`); **No** historical supply logs; **No** locality reliability metrics | Public portal does not expose Jal Kal SCADA or ward supply-hour logs | **Rejected for V1** |
| MoHUA / AMRUT Service Level Benchmarks (SLB) | City benchmark publications | Narrative / PDF reports | City-wide Ghaziabad metrics (`135 LPCD`, `24h` targets); **No** locality separation | Cannot differentiate Vasundhara, Vaishali, Indirapuram, Pratap Vihar, Mohan Nagar | **Deferred** (broader city resolution) |
| CGWB / India-WRIS | `https://indiawris.gov.in/wris/` | JS web portal (`8,834` bytes, `0` direct file links) | Tracks aquifer groundwater depth, **not** municipal tap-water availability | Wrong measure for household tap reliability; requires interactive portal queries | **Rejected for tap-supply metric** |

## 2. V1 Recommendation
- **Exclude Water Availability from V1 locality scoring.** Do not fill missing values with city-wide SLB figures or fabricated estimates.
- **Unlock path for V2:** Obtain zone/ward-level Jal Kal supply schedules/SCADA summaries (Vasundhara Zone vs. Mohan Nagar Zone) or verified structured survey data.
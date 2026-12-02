# Crime Geographic Resolution & Locality Mapping — Ghaziabad

## 1. Available Geographic Resolutions

| Resolution Level | Available? | Source & Coverage | Notes |
|---|---|---|---|
| **District-level** | **Yes** | NCRB *Crime in India* Districtwise `.xlsx` (2021, 2022) | Covers entire **Ghaziabad District** (`14,704` IPC crimes, `5,252` SLL crimes in 2022). |
| **Metropolitan-city-level** | **Yes** | NCRB *Crime in India* Table 1B.1 & 1B.4 (2020–2022) | Covers **Ghaziabad (Metropolitan City)** among 19 Mega Cities >2M pop (`9,860` IPC crimes in 2022; `23.6` lakh 2011 Census pop). **Not interchangeable with District-level.** |
| **Commissionerate-level** | **Metadata only** | UP Police `commgzb` & RTI PDF (2026) | Organizational hierarchy (Zone City, Zone Trans-Hindon, Zone Rural, HQ) exists; no public crime counts published at Commissionerate/Zone level. |
| **Police-station-level** | **No crime counts** | `ghaziabad.nic.in/en/police/` & RTI PDF | 25+ police stations listed with CUG numbers and Zone/ACP hierarchy, but **0 public station-level crime statistics**. |
| **Incident-level (geocoded)** | **No** | CCTNS (`cctnsup.gov.in`) | Requires login; no public geocoded incident feed. |

## 2. Police Station Coordinates & Jurisdiction Boundaries

- **Coordinates:** Neither `ghaziabad.nic.in/en/police/` nor the UP Police RTI PDF provides latitude/longitude coordinates. On `uppolice.gov.in/en/ThanaDetails`, the embedded Google Map fails to render due to a mixed-content/JS error.
- **Jurisdiction Boundaries:** **Not available.** Unlike Lucknow (`lucknow_ps.pdf`) or G.B. Nagar (`notification.pdf`), Police Commissionerate Ghaziabad has **no Gazette jurisdiction notification PDF** and **no GIS/shapefile/beat boundary map** on `uppolice.gov.in`. The `ThanaDetails` page for Indirapuram displays only a one-word text field (`indrapuram`).

## 3. Locality-to-Police-Station Assessment (Five Project Localities)

| Locality | Possible Police Station | Evidence / Source | Jurisdiction Verified? |
|---|---|---|---|
| **Vasundhara** | Indirapuram (or Link Road / Kaushambi) | UP Police RTI PDF (Zone Trans-Hindon: ACP Indirapuram & ACP Sahibabad); Indirapuram PS is physically located in Sector 7, Vasundhara, but physical location does not prove sector-by-sector boundary. | **No** (`Unknown` — no official boundary map) |
| **Vaishali** | Kaushambi / Indirapuram / Link Road | UP Police RTI PDF lists Kaushambi and Indirapuram under ACP Indirapuram, and Link Road under ACP Sahibabad (Zone Trans-Hindon); no official sector-level boundary map. | **No** (`Unknown` — no official boundary map) |
| **Indirapuram** | Indirapuram | `uppolice.gov.in/en/ThanaDetails?d=80&t=597` lists `Jurisdiction of Police Station: indrapuram` (text only, no boundary polygon). | **Partial (name only; boundary unverified)** |
| **Pratap Vihar** | Vijay Nagar | Vijay Nagar PS is in Zone City (`ACP Kotwali`, RTI PDF) adjacent to Pratap Vihar, but no official Gazette/boundary map confirms ward/sector coverage. | **No** (`Unknown` — no official boundary map) |
| **Mohan Nagar** | Sahibabad / Link Road | Sahibabad & Link Road PS are in Zone Trans-Hindon (`ACP Sahibabad`, RTI PDF) near Mohan Nagar, but no official boundary map confirms exact coverage. | **No** (`Unknown` — no official boundary map) |

## 4. What Can and Cannot Be Measured Reliably

- **Can measure reliably:** District-level and Metropolitan-City-level annual crime totals and category breakdowns (violent crime, property crime, crime against women, SLL, cyber crime) for Ghaziabad as macro-level context.
- **Cannot measure reliably:** Locality-level crime rates, relative safety comparisons *between* Vasundhara, Vaishali, Indirapuram, Pratap Vihar, and Mohan Nagar, or police-station-level crime counts. All five localities lie within Ghaziabad District / Trans-Hindon & City zones, so district/city crime data cannot differentiate among them.

# Phase 5 V0.1 — Literature Priors & Exploratory Survey Reference Material

**Linked Methodology:** [docs/phase5_methodology.md](phase5_methodology.md)  
**Active V0.1 Basis:** **Option 2 — Literature-Informed Priors** (Option 1 homebuyer survey was **not** executed in V0.1; no respondent data is fabricated. A non-executed survey protocol is included in Section 3 for optional V1.1 calibration.)

---

## 1. Literature & Planning-Standard References Used for V0.1 Priors

| # | Reference / Standard | Issuing Authority / Citation | Relevance to V0.1 Weighting & Anchors | Where It Differs from Ghaziabad / NCR V1 Context |
|---|---|---|---|---|
| 1 | **Ease of Living Index (EoLI) Framework (2018 & 2020)** | Ministry of Housing and Urban Affairs (MoHUA), Government of India | Defines Indian urban livability pillars (`Quality of Life`: Education, Health, Housing, WASH/SWM, Mobility, Safety, Environment/Recreation). Supports balanced multi-pillar domain allocation across Air/Environment, Mobility, Health, and Education. | EoLI is scored at ULB/city scale (`100+` indicators including municipal finance, WASH, and citizen perception surveys), whereas our V1 system evaluates intra-city Ghaziabad localities without locality-level water, power, or crime data. |
| 2 | **URDPFI Guidelines (2014/2015) & NCRPB Regional Plan 2021/2041** | MoHUA / Town and Country Planning Organisation (TCPO) & NCR Planning Board | Establishes neighborhood-to-sub-city catchment hierarchies (`0.8–1.5 km` local schools/clinics, `2.5–5.0 km` intermediate hospitals, `10–12 sq m/capita` recreational open space). Directly informs our exponential distance-decay parameters ($d_0 = 1.5\text{ km}$ school/clinic, $2.5\text{ km}$ hospital) and half-saturation anchors ($A_{50}$). | URDPFI prescribes normative public-provision targets for greenfield master plans; built-up Ghaziabad sectors rely heavily on private schools/hospitals whose OSM tagging lacks seat/bed capacity and ownership (`82–99%` missing). |
| 3 | **WHO Global Air Quality Guidelines (2021) & CPCB National AQI (NAQI)** | World Health Organization (2021); Central Pollution Control Board (`About_AQI.pdf`) | Establishes particulate matter ($\text{PM}_{2.5}$, $\text{PM}_{10}$) as the dominant chronic environmental health hazard and provides official Indian 0–500 concentration breakpoints. Justifies assigning the joint-highest V1 weight (`0.25`) to Air Quality despite station-proxy uncertainty. | Ghaziabad winter seasonal $\text{PM}_{2.5}$ (`130–202 µg/m³`) exceeds WHO 2021 annual (`5 µg/m³`) and Indian NAAQS (`40 µg/m³`) guidelines by 3–40x. Our V1 proxy excludes 8H `CO`/`O3` and `Pb` and relies on CPCB stations `1.1–5.1 km` away. |
| 4 | **WHO Urban Green Spaces Brief (2016/2017) & Remote-Sensing NDVI Benchmarks** | WHO Regional Office for Europe; standard Sentinel-2 urban vegetation thresholds (`NDVI > 0.20`) | Supports residential greenness as an independent environmental quality domain (`0.15`) and grounds $\text{NDVI} > 0.20$ as active urban vegetation separation from impervious built-up surfaces. | WHO focuses on accessible public green parks within `300 m` walk; Sentinel-2 `10 m` NDVI in Ghaziabad measures *total* vegetative biomass (including private lawns and Pratap Vihar's `21.84%` agricultural grass/cropland) rather than maintained public parks. |
| 5 | **Gravity Accessibility & National TOD Policy (Hansen 1959; MoHUA TOD 2017; DMRC/NCRTC)** | Hansen (1959) *JAIP*; MoHUA National Transit-Oriented Development Policy; DMRC & NCRTC corridor specifications | Justifies exponential distance-decay $A(x) = \sum w_i \exp(-d_i / d_0)$ with tighter Metro TOD decay ($d_0 = 1.5\text{ km}$) vs wider regional RRTS catchment ($d_0 = 2.5\text{ km}$), and explains high commuter weight (`0.25`) for NCR rail transit. | Classic gravity accessibility assumes network travel time or generalized cost; V1 computes WGS84 straight-line geodesic distance from point proxies and omits station frequency, interchange friction, and last-mile road safety. |

---

## 2. How V0.1 Priors Translate into Domain & Sub-Indicator Weights

All V0.1 weights carry the mandatory label: **`V1 survey/literature-informed weights`** (derived from Option 2 literature priors in V0.1; **not** expert-validated or statistically representative).

| Domain | V0.1 Weight | Sub-Indicators & Intra-Domain Split | Rationale & Capping for Data Limitations |
|---|---:|---|---|
| **Air Quality** | `0.25` | `IND-AQI-01` (`1.00`) | Highest chronic health burden in NCR; capped at `0.25` (rather than `0.35+`) because CPCB stations are `1.1–5.1 km` proxies shared by adjacent localities (`Vaishali` & `Indirapuram`). |
| **Operational Transit** | `0.25` | `IND-TRN-01` Metro (`0.65`) + `IND-TRN-02` RRTS (`0.35`) | Highest V1 source verification (`INFRA-01..07`); Metro weighted `65%` for intra-NCR daily frequency vs `35%` for inter-city RRTS. |
| **Healthcare Accessibility** | `0.20` | `IND-HC-01` Hospital (`0.65`) + `IND-HC-02` Clinic (`0.35`) | Core EoLI Health pillar; hospitals weighted higher (`65%`) for acute/emergency reach; domain kept at `0.20` due to OSM missing capacity (`98.5%`) and `~11/21` unmatched Ayushman hospitals. |
| **Education Accessibility** | `0.15` | `IND-EDU-01` School (`1.00`) | Core family amenity; weighted at `0.15` because OSM excludes school quality, board, seats, and `0` verified UDISE matches exist. |
| **Green Environment** | `0.15` | `IND-GRN-01` Sentinel-2 `NDVI > 0.20` (`1.00`) | Cloud-free `10 m` objective coverage; weighted at `0.15` because total NDVI conflates public parks with private/agricultural vegetation. |

---

## 3. Optional V1.1 Homebuyer Priority Survey Protocol (Not Executed in V0.1)

If Option 1 exploratory calibration (`n = 20–30` Ghaziabad/NCR homebuyers) is conducted in a future iteration:
- **Recruitment & Disclosure:** Convenience sample of active NCR homebuyers/renters; record aggregate tenure (`buyer` vs `renter`), household composition (`with/without school-age children`), and target budget tier (non-identifying).
- **Instrument (100-Point Budget Allocation):** Ask respondents to allocate `100` priority points across the 5 V1 scored domains (*Air Quality*, *Operational Metro/RRTS Transit*, *Hospital & Clinic Access*, *School Access*, *Green Environment*), plus an optional open ranking of *Water* and *Power* to document V2 demand without contaminating V1 weights.
- **Mandatory Caveat:** Results from `n = 20–30` convenience respondents remain exploratory priors and must never be reported as statistically representative of all NCR homebuyers.

# Temporal Alignment Reference (Phase 3)

| Dataset | Observation Period | Granularity | Timezone / Basis | Limitations & Alignment Rules |
|---|---|---|---|---|
| **CPCB 24H AQI** | `2021-01-01` – `2026-11-30` | Daily (24H) | `Asia/Kolkata (+05:30)` | 5 pollutants only (`CO`/`O3` 24H & `Pb` excluded); `2026` new stations sparse |
| **OSM Education & Healthcare** | `2026-12-03` | Snapshot | UTC | Point-in-time Overpass snapshot; no historical time series |
| **Sentinel-2 L2A NDVI** | `2021-10-11`, `2025-04-08`, `2026-11-29` | Seasonal scenes | UTC acquisition date | Must compare identical seasons only (`PB 3.0` vs `PB 5.x` offset) |
| **OSM Green Spaces & Transit** | `2026-12-05` – `2026-12-06` | Snapshot | UTC | Operational `INFRA-01..07` gated by `actual_completion_date` (`INFRA-04` `2023-10-20`, `INFRA-05` `2026-02-22`) |
| **NCRB & UP SCRB Crime** | `2010–2022` | Annual | Calendar year | `2023–2024` NCRB & `2017–2024` SCRB missing; `IPC -> BNS` break Jul 2024 |
| **99acres Asking Prices** | `2022-Q1` – `2026-Q4` | Quarterly | Calendar quarter | `2026-Q4` is partial (`Till Nov 2026`, `is_partial_period=true`); `33` missing cells; `INTERNAL_ONLY` |
| **NHB RESIDEX (Ghaziabad)** | `2018-Q2` – `2025-Q4` | Quarterly | Calendar quarter | `HPI@Market` `N/A` after `2024-Q3` |
| **RBI HPI (Delhi)** | `2010-Q2` – `2025-Q1` | Quarterly | Calendar quarter | Delhi city-level context only |

*Open Decision:* Formal cross-domain temporal alignment window for Phase 4 composite scoring and ML backtesting remains open until scoring weights are finalized.

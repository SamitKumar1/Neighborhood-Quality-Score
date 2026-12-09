# Phase 3, Task 3.7 — API Data Dictionary

All public endpoints are mounted under `/api/v1`:

| Method & Path | Purpose | Key Query Params | Key Safeguards |
|---|---|---|---|
| `GET /api/v1/health` | Service health check | — | Compatible with `BackendStatus.tsx` |
| `GET /api/v1/localities` | List 5 canonical localities | — | Mohan Nagar `low` confidence, `boundary_availability_status=unavailable` |
| `GET /api/v1/localities/compare` | Side-by-side comparison | `ids` (1–5 codes) | No arbitrary composite ranking; excludes `99acres` |
| `GET /api/v1/localities/{id}` | Canonical locality details | — | `404` on unknown code; lists unavailable domains |
| `GET /api/v1/localities/{id}/overview` | Multi-domain locality overview | — | Explicit `unavailable_indicators` (`water`, `power`, `locality_property_prices`) |
| `GET /api/v1/localities/{id}/aqi` | Station-level AQI context | `pollutant`, `start_date`, `end_date`, `limit`, `offset` | 5 V1 pollutants (`CO`/`O3` 24H rejected `400`); Pratap Vihar `>5 km` warning |
| `GET /api/v1/localities/{id}/schools` | Nearby education facilities | `radius_km`, `category`, `limit`, `offset` | `school` kept separate from `college`/`kindergarten`/`university`; ODbL |
| `GET /api/v1/localities/{id}/healthcare` | Nearby healthcare facilities | `radius_km`, `category`, `limit`, `offset` | 8 categories kept separate; ODbL |
| `GET /api/v1/localities/{id}/green-cover` | NDVI & OSM green spaces | `start_date`, `end_date`, `limit`, `offset` | `satellite_vegetation` and `osm_green_spaces` strictly separated |
| `GET /api/v1/localities/{id}/transit` | Operational transit proximity | `infrastructure_type` | `INFRA-01`–`07` only; `INFRA-08`/`09` excluded; straight-line caveat |
| `GET /api/v1/localities/{id}/crime` | Ghaziabad macro crime context | `year`, `crime_category`, `limit`, `offset` | `district_and_metro_city` macro context only |
| `GET /api/v1/localities/{id}/property-prices` | Eligible market context | — | Returns `SOURCE_NOT_CLEARED` for locality prices; `NHB` Ghaziabad & `RBI` Delhi separate |
| `GET /api/v1/sources` | Public-safe dataset metadata | — | Exposes `publication_eligibility` & attribution without restricted rows |

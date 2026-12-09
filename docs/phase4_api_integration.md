# Phase 4 — API Integration & Contract Verification

**Date:** 2026-12-10  
**Configuration:** `VITE_API_BASE_URL` (default `http://127.0.0.1:8000/api/v1`) and backend `FRONTEND_ORIGIN` CORS whitelist (`http://localhost:5173,http://127.0.0.1:5173,http://localhost:4173`).

---

## 1. Integrated Endpoints & Contracts

| Frontend Service Method | Backend Endpoint | Phase 4 Enhancements Applied |
|---|---|---|
| `getHealth` | `GET /api/v1/health` | Uncached (`useCache: false`) live connectivity probe |
| `getLocalities` | `GET /api/v1/localities` | Populates `LocalitiesProvider`, `DashboardPage`, `LocalitySearch` |
| `getLocalityDetail` | `GET /api/v1/localities/{id}` | Consumed by `LocalityReportPage` for verification timestamps & accessibility counts |
| `getLocalityOverview` | `GET /api/v1/localities/{id}/overview` | Enriched in Phase 4 with `future_infrastructure_context` |
| `getLocalityAqi` | `GET /api/v1/localities/{id}/aqi` | Enforces 5 approved V1 pollutants + `startDate > endDate` client check |
| `getLocalitySchools` | `GET /api/v1/localities/{id}/schools` | Filters by `radius_km`, `category`, `limit`, `offset` |
| `getLocalityHealthcare` | `GET /api/v1/localities/{id}/healthcare` | Separates hospitals, clinics, pharmacies, doctors, centres, dentists, labs |
| `getLocalityGreenCover` | `GET /api/v1/localities/{id}/green-cover` | Returns independent Sentinel-2 NDVI and OSM GeoJSON green-space arrays |
| `getLocalityTransit` | `GET /api/v1/localities/{id}/transit` | Operational INFRA-01..07 assets with GeoJSON & optional `infrastructure_type` |
| `getLocalityCrime` | `GET /api/v1/localities/{id}/crime` | Added `CrimeResponse` + year/category filter support (Ghaziabad macro only) |
| `getLocalityFutureInfrastructure` | `GET /api/v1/localities/{id}/future-infrastructure` | Enriched `FutureProjectOut` with `approval_date`, `construction_start_date`, `description`, `last_verified_at`, `impact_verified_at`, `impact_source_dataset_code` |
| `getFutureInfrastructureRegistry` | `GET /api/v1/future-infrastructure` | Added cross-locality project & association registry endpoint |
| `getLocalityPropertyPrices` | `GET /api/v1/localities/{id}/property-prices` | Enforces `PublicationPolicy` on `market_benchmarks` & returns all 117 historical rows (`limit=250`) |
| `compareLocalities` | `GET /api/v1/localities/compare` | 2-to-5 canonical locality comparison with `future_infrastructure_context` |
| `getSources` | `GET /api/v1/sources` | Feeds `SourcesPage`, `EvidencePanel`, and `LocalityReportPage` public source table |

---

## 2. Client Caching & Error Handling

- **Error Extraction**: `frontend/src/services/api.ts` parses FastAPI's sanitized `{"error": {"code", "message"}}` JSON body into `ApiError`.
- **Cache Policy**: Bounded 60s TTL in-memory GET cache (`MAX_CACHE_ENTRIES = 60`), automatically cleared by `useApiQuery`'s `refetch()` handler and cancelled cleanly via `AbortController` on unmount or dependency changes.

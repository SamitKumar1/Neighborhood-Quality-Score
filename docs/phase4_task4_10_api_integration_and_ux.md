# Phase 4 — Task 4.10: Complete Frontend-Backend Integration and Responsive UX

**Date:** 2026-12-10  
**Scope:** End-to-end API integration, TypeScript safety, application state handling, responsive layout breakpoints, performance optimization, and environment security configuration.

---

## 1. FastAPI Backend ↔ React/TypeScript Integration Map

Base URL is configured exclusively via `VITE_API_BASE_URL` (default `http://127.0.0.1:8000/api/v1`, documented in `frontend/.env.example`):

| Backend Endpoint | `apiClient` Method | TypeScript Response Contract | Primary Frontend Consumer(s) |
|---|---|---|---|
| `GET /health` | `getHealth` | `HealthResponse` | `BackendStatus` |
| `GET /localities` | `getLocalities` | `LocalityListResponse` | `LocalitiesProvider`, `DashboardPage`, `LocalitySearch`, `ComparisonPage`, `MapExplorerPage` |
| `GET /localities/{id}` | `getLocalityDetail` | `LocalityDetailResponse` | `LocalityReportPage` |
| `GET /localities/{id}/overview` | `getLocalityOverview` | `LocalityOverviewResponse` | `LocalityProfilePage`, `LocalityOverviewDashboard`, `LocalityReportPage` |
| `GET /localities/{id}/aqi` | `getLocalityAqi` | `AqiResponse` | `AqiDashboard`, `MapExplorerPage`, `LocalityReportPage` |
| `GET /localities/{id}/schools` | `getLocalitySchools` | `SchoolsResponse` | `EducationDashboard`, `MapExplorerPage`, `LocalityReportPage` |
| `GET /localities/{id}/healthcare` | `getLocalityHealthcare` | `HealthcareResponse` | `HealthcareDashboard`, `MapExplorerPage`, `LocalityReportPage` |
| `GET /localities/{id}/green-cover` | `getLocalityGreenCover` | `GreenCoverResponse` | `GreenCoverDashboard`, `MapExplorerPage`, `LocalityReportPage` |
| `GET /localities/{id}/transit` | `getLocalityTransit` | `TransitResponse` | `OperationalTransitDashboard`, `MapExplorerPage`, `LocalityReportPage` |
| `GET /localities/{id}/crime` | `getLocalityCrime` | `CrimeResponse` | `CrimeContextDashboard`, `LocalityReportPage` |
| `GET /localities/{id}/future-infrastructure` | `getLocalityFutureInfrastructure` | `FutureInfrastructureResponse` | `LocalityFutureInfrastructureDashboard`, `MapExplorerPage`, `LocalityReportPage` |
| `GET /future-infrastructure` | `getFutureInfrastructureRegistry` | `FutureInfrastructureRegistryResponse` | `FutureInfrastructurePage`, `FutureProjectDetailDrawer` |
| `GET /localities/{id}/property-prices` | `getLocalityPropertyPrices` | `PropertyPricesResponse` | `RealEstateDashboard`, `RealEstatePage`, `LocalityReportPage` |
| `GET /localities/compare?ids=...` | `compareLocalities` | `LocalityComparisonResponse` | `ComparisonPage`, `ComparisonMatrixTable`, `ComparisonMap` |
| `GET /sources` | `getSources` | `SourcesResponse` | `SourcesPage`, `EvidencePanel`, `LocalityReportPage` |

---

## 2. Error Handling, Input Validation & Application States

- **Sanitized Error Extraction (`frontend/src/services/api.ts`)**: `parseErrorPayload` extracts FastAPI's structured `{"error": {"code", "message"}}` JSON response into `ApiError(statusCode, message, errorCode)`.
- **Client-Side + Server-Side Input Validation**:
  - Invalid locality slugs in `/locality/:id` and `/report/:id` render actionable recovery cards linking back to the 5 canonical pilot localities.
  - Date pickers in `AqiDashboard` and `GreenCoverDashboard` block `startDate > endDate` before issuing failed requests and provide one-click reset.
  - `ComparisonPage` enforces 2 to 5 canonical localities (`canCompare`).
- **Missingness & Unavailable States**:
  - `NULL` AQI pollutant days, `NULL` future infrastructure distances, and trailing missing `NHB HPI@Market` quarters remain null/gapped (`connectgaps: false` in Plotly) rather than zero-imputed.
  - `Water Availability` and `Power Reliability` display `Status: Not yet available — data collection and methodology pending.`
  - `99acres` locality asking prices remain withheld (`SOURCE_NOT_CLEARED`).

---

## 3. Performance & Bundle Architecture

1. **Route-Level Code Splitting (`frontend/src/app/routes/AppRouter.tsx`)**: All 9 top-level pages use `React.lazy()` wrapped in `<Suspense fallback={<LoadingState />} />`.
2. **Vendor Chunk Separation (`frontend/vite.config.ts`)**: `rolldownOptions.output.manualChunks` isolates `vendor-react`, `vendor-maplibre`, and `vendor-plotly` from the main `index.js` entrypoint, reducing initial app entry payload to ~20.7 kB (~6.8 kB gzip) and deferring heavy visualization libraries until routes mount.
3. **Bounded GET Cache (`frontend/src/services/api.ts`)**: Implements a 60-second TTL in-memory cache (`MAX_CACHE_ENTRIES = 60`) for read-only GET endpoints (`/sources`, `/localities`, tab switches) paired with `AbortController` cleanup in `useApiQuery` and `clearApiCache()` on manual retry (`refetch()`).
4. **Map GeoJSON Clustering**: MapLibre clusters dense OSM layers (`education-src`, `hospitals-src`, `clinics-src`) up to zoom 14 (`clusterRadius: 40`).

---

## 4. Responsive Design Verification

- **Desktop (`>= 1024px`)**: Full inline navigation with search bar and backend status indicator, multi-column dashboard grids, side-by-side map + layer inspector (`3:1`), and full-width comparison matrices.
- **Tablet (`768px–1023px`)**: Responsive 2-column card grids, horizontally scrollable navigation links, adapted 460 px map container (`sm:h-[460px]`), and horizontally scrollable `DataTable` wrappers (`overflow-x-auto`).
- **Mobile (`< 768px`)**: Collapsible hamburger navigation drawer with integrated `LocalitySearch`, single-column card stacking, 380 px responsive map height, scrollable multi-locality comparison matrix, and `@media print` stylesheet support for PDF reports.

---

## 5. Security, CORS & Configuration

- **CORS (`backend/app/core/config.py` & `.env.example`)**: `FRONTEND_ORIGIN` explicitly permits `http://localhost:5173,http://127.0.0.1:5173,http://localhost:4173` via environment configuration (never wildcard `*` origins in production).
- **No Frontend Secrets**: Only `VITE_API_BASE_URL` is consumed in client code; database credentials and API keys remain strictly server-side in `backend/.env` (gitignored).
- **Publication Gate Preservation**: Restricted 99acres data remains blocked at `PublicationPolicy` and the `public_property_price_observations` view across all public endpoints and exported reports.

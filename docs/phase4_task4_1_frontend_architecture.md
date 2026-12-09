# Phase 4, Task 4.1 — Frontend Architecture and Design System

**Date:** 2026-12-09  
**Stack:** React 19, TypeScript 6, Vite 8, Tailwind CSS 4, React Router 7, **Plotly** (`plotly.js-dist-min`)

---

## 1. Module Structure (`frontend/src/`)

- `app/` — `routes/AppRouter.tsx`, `layouts/MainLayout.tsx`, `providers/AppProviders.tsx`
- `components/`:
  - `common/` — `Badge.tsx`, `Button.tsx`, `Tabs.tsx`, `FilterBar.tsx`, `Tooltip.tsx`, `Drawer.tsx`
  - `cards/` — `Card.tsx`, `DisclosureBanner.tsx`
  - `charts/` — `PlotlyChart.tsx`, `TimeSeriesChart.tsx`, `ComparisonBarChart.tsx`, `DistributionChart.tsx`
  - `feedback/` — `LoadingState.tsx`, `ErrorState.tsx`, `EmptyState.tsx`, `UnavailableState.tsx`
  - `indicators/` — `IndicatorHeader.tsx`
  - `layout/` — `Header.tsx`, `Footer.tsx`, `BackendStatus.tsx`
  - `map/` — `MapPlaceholder.tsx` (MapLibre GL JS container for Task 4.2)
  - `tables/` — `DataTable.tsx`
- `features/` — `overview/`, `locality/`, `comparison/`, `reports/`, `aqi/`, `education/`, `healthcare/`, `green-cover/`, `transit/`, `future-infrastructure/`, `water/`, `power/`, `real-estate/`
- `services/api.ts` — Centralized typed HTTP client reading `VITE_API_BASE_URL` with `AbortSignal` support and `ApiError`.
- `hooks/useApiQuery.ts` — Reusable request hook with automatic `AbortController` cancellation, loading, error, and `refetch`.
- `types/api.ts` — TypeScript response contracts aligned with `/api/v1/` FastAPI schemas.
- `utils/confidence.ts` — Confidence-to-badge tone mapping.
- `styles/tokens.css` — CSS custom properties for typography, surfaces, and semantic confidence colors (`High`, `Medium`, `Low`, `Unavailable`).

## 2. Charting Standard

**Plotly (`plotly.js-dist-min`)** is the sole designated charting library:
- `TimeSeriesChart` sets `connectgaps: false` so missing periods remain visible gaps (never bridged or coerced to zero) and highlights partial periods (`isPartial`) with dotted markers.
- `ComparisonBarChart` and `DistributionChart` preserve units and distinct categories.

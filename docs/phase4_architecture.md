# Phase 4 — Frontend Architecture (`NeighbourhoodIQ`)

**Date:** 2026-12-10  
**Stack:** React 19, TypeScript 6, Vite 8 (Rolldown), Tailwind CSS 4, React Router 7, MapLibre GL JS, Plotly (`plotly.js-dist-min`).

---

## 1. Module Directory Structure

```text
frontend/src/
  app/
    layouts/MainLayout.tsx          # Header + main container + Footer shell
    providers/                      # AppProviders, LocalitiesProvider (canonical registry context)
    routes/AppRouter.tsx            # React.lazy() code-split route table wrapped in Suspense
  components/
    cards/                          # Card, DisclosureBanner
    charts/                         # PlotlyChart, TimeSeriesChart, DistributionChart, ComparisonBarChart
    common/                         # Badge, Button, Drawer, FilterBar, Tabs, Tooltip
    feedback/                       # LoadingState, ErrorState, EmptyState, UnavailableState
    indicators/                     # IndicatorHeader, IndicatorSummaryCard, EvidencePanel, ConfidenceTaxonomyCard, EvidenceDetailTrigger
    layout/                         # Header (desktop/tablet/mobile), Footer, BackendStatus
    map/                            # InteractiveMap, MapLayerControls, MapLegend, FeatureDetailsPanel, AccessibilitySummaryPanel, mapLayers.ts
    tables/                         # DataTable
  features/
    aqi/                            # AqiDashboard (5 approved 24H pollutants)
    comparison/                     # ComparisonPage, ComparisonSelector, ComparabilitySafeguardsCard, ComparisonMatrixTable, ComparisonMap
    crime/                          # CrimeContextDashboard (Ghaziabad macro context)
    education/                      # EducationDashboard (school counts vs non-school categories)
    future-infrastructure/          # FutureInfrastructurePage, LocalityFutureInfrastructureDashboard, FutureProjectCard, FutureProjectDetailDrawer
    green-cover/                    # GreenCoverDashboard (Sentinel-2 NDVI separate from OSM green spaces)
    healthcare/                     # HealthcareDashboard (hospitals, clinics, other categories separate)
    locality/                       # LocalitySearch, LocalityCard, LocalityProfilePage, MapExplorerPage
    overview/                       # DashboardPage, LocalityOverviewDashboard
    power/                          # PowerReliabilityCard (unavailable V1 placeholder)
    real-estate/                    # RealEstatePage, RealEstateDashboard, MarketTerminologyCard
    reports/                        # SourcesPage, MethodologySection, MethodologyPage, LocalityReportPage
    transit/                        # OperationalTransitDashboard (INFRA-01..07 operational only)
    water/                          # WaterAvailabilityCard (unavailable V1 placeholder)
  hooks/                            # useApiQuery, useLocalities
  services/api.ts                   # Centralized fetch client, ApiError parser, 60s GET TTL cache
  styles/tokens.css                 # Visual design tokens
  types/api.ts                      # Strictly typed API contracts mirroring FastAPI Pydantic schemas
  utils/confidence.ts               # Backend confidence-to-tone mapping
```

---

## 2. Architectural Principles

1. **Single Authoritative Source**: All locality identifiers, coordinates, indicator values, geodesic distances, and disclosures originate from the FastAPI PostgreSQL/PostGIS backend (`GET /api/v1/*`). The frontend maintains zero competing registries or scoring calculations.
2. **Product Pillar Separation**:
   - **Current Neighbourhood Context**: `overview`, `aqi`, `schools`, `healthcare`, `green-cover`, `transit`, `crime`, `water`, `power`.
   - **Future Infrastructure Intelligence**: `/future-infrastructure` and `future-infra` tab (`INFRA-08`, `INFRA-09`), excluded from operational transit and Current Quality Score.
   - **Real Estate Market Intelligence**: `/real-estate` and `property-prices` tab (`NHB RESIDEX` Ghaziabad + `RBI HPI` Delhi benchmarks, `99acres` gated).
3. **Code Splitting & Bundle Isolation**: `AppRouter.tsx` lazily loads all 9 route views; `vite.config.ts` isolates `vendor-react`, `vendor-maplibre`, and `vendor-plotly` into dedicated bundles (`index` entrypoint `20.65 kB` / `6.83 kB` gzip).

import React, { Suspense, lazy } from 'react';
import { Route, Routes } from 'react-router-dom';
import { MainLayout } from '../layouts/MainLayout';
import { LoadingState } from '../../components/feedback/LoadingState';
import { EmptyState } from '../../components/feedback/EmptyState';

const DashboardPage = lazy(() =>
  import('../../features/overview/DashboardPage').then((m) => ({
    default: m.DashboardPage,
  })),
);
const MapExplorerPage = lazy(() =>
  import('../../features/locality/MapExplorerPage').then((m) => ({
    default: m.MapExplorerPage,
  })),
);
const LocalityProfilePage = lazy(() =>
  import('../../features/locality/LocalityProfilePage').then((m) => ({
    default: m.LocalityProfilePage,
  })),
);
const ComparisonPage = lazy(() =>
  import('../../features/comparison/ComparisonPage').then((m) => ({
    default: m.ComparisonPage,
  })),
);
const FutureInfrastructurePage = lazy(() =>
  import('../../features/future-infrastructure/FutureInfrastructurePage').then((m) => ({
    default: m.FutureInfrastructurePage,
  })),
);
const RealEstatePage = lazy(() =>
  import('../../features/real-estate/RealEstatePage').then((m) => ({
    default: m.RealEstatePage,
  })),
);
const SourcesPage = lazy(() =>
  import('../../features/reports/SourcesPage').then((m) => ({
    default: m.SourcesPage,
  })),
);
const MethodologyPage = lazy(() =>
  import('../../features/reports/MethodologyPage').then((m) => ({
    default: m.MethodologyPage,
  })),
);
const LocalityReportPage = lazy(() =>
  import('../../features/reports/LocalityReportPage').then((m) => ({
    default: m.LocalityReportPage,
  })),
);
const ScoringDiagnosticsPage = lazy(() =>
  import('../../features/scoring/ScoringDiagnosticsPage').then((m) => ({
    default: m.ScoringDiagnosticsPage,
  })),
);
const TermsAndPrivacyPage = lazy(() =>
  import('../../features/reports/TermsAndPrivacyPage').then((m) => ({
    default: m.TermsAndPrivacyPage,
  })),
);
const ChangelogPage = lazy(() =>
  import('../../features/reports/ChangelogPage').then((m) => ({
    default: m.ChangelogPage,
  })),
);
const ReportIssuePage = lazy(() =>
  import('../../features/reports/ReportIssuePage').then((m) => ({
    default: m.ReportIssuePage,
  })),
);

export const AppRouter: React.FC = () => (
  <Suspense fallback={<LoadingState message="Loading module…" />}>
    <Routes>
      <Route path="/" element={<MainLayout />}>
        <Route index element={<DashboardPage />} />
        <Route path="map" element={<MapExplorerPage />} />
        <Route path="locality/:id" element={<LocalityProfilePage />} />
        <Route path="report/:id" element={<LocalityReportPage />} />
        <Route path="future-infrastructure" element={<FutureInfrastructurePage />} />
        <Route path="real-estate" element={<RealEstatePage />} />
        <Route path="compare" element={<ComparisonPage />} />
        <Route path="scoring" element={<ScoringDiagnosticsPage />} />
        <Route path="methodology" element={<MethodologyPage />} />
        <Route path="sources" element={<SourcesPage />} />
        <Route path="terms" element={<TermsAndPrivacyPage />} />
        <Route path="privacy" element={<TermsAndPrivacyPage />} />
        <Route path="changelog" element={<ChangelogPage />} />
        <Route path="report-issue" element={<ReportIssuePage />} />
        <Route
          path="*"
          element={
            <EmptyState
              title="Page not found"
              description="Select Dashboard, Map, Future Infra, Real Estate, Compare, or Reports & Sources from the navigation."
            />
          }
        />
      </Route>
    </Routes>
  </Suspense>
);

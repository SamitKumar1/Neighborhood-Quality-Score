import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { apiClient } from '../../services/api';
import { useApiQuery } from '../../hooks/useApiQuery';
import { useLocalities } from '../../hooks/useLocalities';
import { Card } from '../../components/cards/Card';
import { Badge } from '../../components/common/Badge';
import { Button } from '../../components/common/Button';
import { Tabs, type TabItem } from '../../components/common/Tabs';
import { DataTable } from '../../components/tables/DataTable';
import { LoadingState } from '../../components/feedback/LoadingState';
import { ErrorState } from '../../components/feedback/ErrorState';
import { DisclosureBanner } from '../../components/cards/DisclosureBanner';
import type { SourceDatasetOut } from '../../types/api';
import { MethodologySection } from './MethodologySection';

const HUB_TABS: TabItem[] = [
  { id: 'sources', label: 'Data Source Registry' },
  { id: 'methodology', label: 'Methodology & Confidence' },
  { id: 'reports', label: 'Locality Reports (PDF)' },
];

export const SourcesPage: React.FC = () => {
  const [activeTab, setActiveTab] = useState<string>('sources');
  const { localities } = useLocalities();
  const { data, loading, error, refetch } = useApiQuery(
    (signal) => apiClient.getSources(signal),
    [],
  );

  if (loading) return <LoadingState message="Loading source registry metadata…" />;
  if (error || !data) {
    return <ErrorState message={error || 'Unable to load sources.'} onRetry={refetch} />;
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-lg font-bold text-slate-900">
            Reports, Data Sources &amp; Methodology
          </h1>
          <p className="text-xs text-slate-500">
            Verify source provenance, publication/ML eligibility, documented methodology, and exportable locality dossiers.
          </p>
        </div>
        <Link to="/methodology">
          <Button size="sm" variant="secondary">
            Standalone Methodology Page →
          </Button>
        </Link>
      </div>

      <DisclosureBanner title="Attribution & Licensing" items={data.disclosures} tone="info" />

      <Tabs items={HUB_TABS} activeId={activeTab} onChange={setActiveTab} />

      {activeTab === 'sources' && (
        <Card
          title={`Data Source Registry (${data.count} Datasets)`}
          subtitle="Tracks organization, resolution, temporal coverage, license terms, and three independent eligibility classifications."
        >
          <DataTable<SourceDatasetOut>
            rowKey={(r) => r.dataset_code}
            rows={data.datasets}
            columns={[
              {
                key: 'code',
                header: 'Dataset',
                render: (r) => (
                  <div>
                    <span className="font-mono font-semibold text-slate-900 block">
                      {r.dataset_code}
                    </span>
                    <span className="text-[11px] text-slate-500">{r.dataset_name}</span>
                  </div>
                ),
              },
              { key: 'org', header: 'Organization', render: (r) => r.organization },
              { key: 'res', header: 'Resolution', render: (r) => r.geographic_resolution },
              {
                key: 'temp',
                header: 'Temporal Coverage',
                render: (r) => r.temporal_coverage || '—',
              },
              {
                key: 'pub',
                header: 'Publication Gate',
                render: (r) => (
                  <Badge
                    tone={
                      r.publication_eligibility === 'gated_pending_licensing'
                        ? 'low'
                        : 'high'
                    }
                  >
                    {r.publication_eligibility}
                  </Badge>
                ),
              },
              {
                key: 'score',
                header: 'Scoring Elig.',
                render: (r) => r.scoring_eligibility,
              },
              {
                key: 'ml',
                header: 'ML Eligibility',
                render: (r) => (
                  <div>
                    <span className="font-medium">{r.ml_eligibility}</span>
                    {r.ml_eligibility_reason && (
                      <p className="text-[11px] text-slate-500 max-w-xs">
                        {r.ml_eligibility_reason}
                      </p>
                    )}
                  </div>
                ),
              },
            ]}
          />
        </Card>
      )}

      {activeTab === 'methodology' && <MethodologySection />}

      {activeTab === 'reports' && (
        <Card
          title="Consolidated 15-Section Locality Reports (Print / PDF Ready)"
          subtitle="Each dossier excludes restricted 99acres data, preserves missingness, and retains full source attribution."
        >
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {localities.map((loc) => (
              <div
                key={loc.locality_code}
                className="rounded-xl border border-slate-200 bg-slate-50/60 p-4 space-y-2.5"
              >
                <div className="flex items-center justify-between gap-2">
                  <h3 className="text-sm font-bold text-slate-900">{loc.name}</h3>
                  <Badge
                    tone={
                      loc.coordinate_confidence === 'low' ? 'low' : 'high'
                    }
                  >
                    {loc.coordinate_confidence} conf.
                  </Badge>
                </div>
                <p className="text-xs text-slate-600">
                  {loc.city}, {loc.district}, {loc.state}
                </p>
                <Link to={`/report/${loc.locality_code}`} className="inline-block">
                  <Button size="sm" variant="primary">
                    Open Consolidated Report →
                  </Button>
                </Link>
              </div>
            ))}
          </div>
        </Card>
      )}
    </div>
  );
};
